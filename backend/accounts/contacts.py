"""Descubrimiento sin autorización implícita y vínculos de consentimiento mutuo."""

from uuid import UUID

from django.core.signing import BadSignature, Signer
from django.db import transaction
from django.db.models import Q

from .models import Account, Block, Relation
from .profiles import missing, require_fields
from .security import Problem, limit


def clients():
    return Account.objects.filter(role="CLIENT", is_active=True, verified_at__isnull=False)


def blocks(a, b):
    return Block.objects.filter(Q(blocker=a, blocked=b) | Q(blocker=b, blocked=a))


def identity(user):
    return {
        "id": user.pk,
        "username": user.username,
        "display_name": getattr(getattr(user, "profile", None), "display_name", "")
        or user.username,
    }


def describe(pair, user):
    return {
        "id": pair.pk,
        "sender_id": pair.sender_id,
        "recipient_id": pair.high_id if pair.sender_id == pair.low_id else pair.low_id,
        "state": pair.state,
        "peer": identity(pair.other(user)),
    }


def qr():
    return Signer(salt="contacts.discovery.v1")


def resolve(user, data):
    limit("discovery", str(user.pk), 60)
    if set(data) not in ({"username"}, {"qr_token"}):
        raise Problem("Indica un usuario o un código QR.")
    value = next(iter(data.values()))
    if not isinstance(value, str) or not value.strip() or len(value) > 128:
        raise Problem("Revisa el usuario o código QR.")
    if "username" in data:
        target = clients().filter(username__iexact=value.strip().removeprefix("@")).first()
    else:
        try:
            if not value.startswith("LD1:"):
                raise ValueError
            pk = UUID(qr().unsign(value.strip()[4:]))
        except (BadSignature, ValueError) as exc:
            raise missing() from exc
        target = clients().filter(pk=pk).first()
    if not target or blocks(user, target).exists():
        raise missing()
    if target.pk == user.pk:
        raise Problem("Este es tu propio perfil.")
    return identity(target)


def mine(user):
    outgoing = Block.objects.filter(blocker=user).values_list("blocked_id", flat=True)
    incoming = Block.objects.filter(blocked=user).values_list("blocker_id", flat=True)
    pairs = (
        Relation.objects.filter(Q(low=user) | Q(high=user))
        .filter(low__in=clients(), high__in=clients())
        .select_related("low__profile", "high__profile")
        .order_by("-created_at", "pk")
    )
    active = pairs.filter(state__in=["ACCEPTED", "PENDING"]).exclude(
        Q(low_id__in=incoming)
        | Q(high_id__in=incoming)
        | Q(low_id__in=outgoing)
        | Q(high_id__in=outgoing)
    )
    blocked = pairs.filter(state="BLOCKED").filter(Q(low_id__in=outgoing) | Q(high_id__in=outgoing))
    return {"items": [describe(p, user) for p in (active | blocked)], "next_cursor": None}


def conflict():
    return Problem(
        "La relación cambió o ya existe. Actualiza tus contactos.", 409, "RELATION_CONFLICT"
    )


def block(user, other, pair):
    if not pair:
        low, high = sorted([user.pk, other.pk])
        pair = Relation.objects.create(low_id=low, high_id=high, sender=user, state="BLOCKED")
    Block.objects.get_or_create(blocker=user, blocked=other)
    pair.state = "BLOCKED"
    return describe(pair, user)


def transition(user, other, pair, action):
    if action == "UNBLOCK":
        if (
            pair.state != "BLOCKED"
            or not Block.objects.filter(blocker=user, blocked=other).delete()[0]
        ):
            raise missing()
        pair.state = "BLOCKED" if blocks(user, other).exists() else "REMOVED"
    elif blocks(user, other).exists():
        raise missing()
    elif action == "BLOCK":
        return block(user, other, pair)
    elif action == "REMOVE" and pair.state == "ACCEPTED":
        pair.state = "REMOVED"
    elif action in ("ACCEPT", "CANCEL", "REJECT") and pair.state == "PENDING":
        if (action == "CANCEL") != (pair.sender_id == user.pk):
            raise Problem("No puedes realizar esta acción.", 403, "FORBIDDEN")
        pair.state = {"CANCEL": "CANCELLED", "ACCEPT": "ACCEPTED", "REJECT": "REJECTED"}[action]
    else:
        raise conflict()
    pair.save(update_fields=["state"])
    return describe(pair, user)


@transaction.atomic
def change(user, route, data, sid):
    if sid:
        require_fields(data, ["action"])
        if data["action"] not in ("ACCEPT", "REJECT", "CANCEL", "REMOVE", "BLOCK", "UNBLOCK"):
            raise Problem("Acción desconocida.")
        original = Relation.objects.filter(Q(low=user) | Q(high=user), pk=sid).first()
        if not original:
            raise missing()
        target = original.high_id if original.low_id == user.pk else original.low_id
    else:
        require_fields(data, ["user_id"])
        try:
            target = UUID(str(data["user_id"]))
        except ValueError as exc:
            raise Problem("Identificador no válido.") from exc
    if target == user.pk:
        raise Problem("No puedes agregarte ni bloquearte.")
    low, high = sorted([user.pk, target])
    locked = {pk: clients().select_for_update().filter(pk=pk).first() for pk in (low, high)}
    other = locked[target]
    if not other or not locked[user.pk]:
        raise missing()
    pair = Relation.objects.select_for_update().filter(low_id=low, high_id=high).first()
    if sid:
        if not pair or pair.pk != sid:
            raise missing()
        return transition(user, other, pair, data["action"])
    if route == "blocks":
        if Block.objects.filter(blocker=other, blocked=user).exists():
            raise missing()
        block(user, other, pair)
        return None
    if blocks(user, other).exists():
        raise missing()
    if pair:
        if pair.state not in ("REJECTED", "CANCELLED", "REMOVED"):
            raise conflict()
        pair.delete()
    return describe(Relation.objects.create(low_id=low, high_id=high, sender=user), user)


def dispatch(request, user, route, data, sid):
    if user.role != "CLIENT":
        raise Problem("Solo para clientes.", 403, "FORBIDDEN")
    if route == "me/qr":
        return {"qr_token": "LD1:" + qr().sign(user.pk.hex)}
    if route == "contacts/resolve":
        return resolve(user, data)
    if request.method == "GET":
        return mine(user)
    return change(user, route, data, sid)
