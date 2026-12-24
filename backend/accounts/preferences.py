"""Preferencias con una política independiente por valor (ADR-003)."""

from django.db import transaction
from django.db.models import Exists, Q

from .models import Account, Policy, Preference, Recipient
from .profiles import contacts, missing, require_fields, validate_access
from .security import Problem


def page(items):
    return {"items": items, "next_cursor": None}


def own(user):
    rows = Preference.objects.filter(account=user, policy__owner=user).select_related("policy")
    eligible = {r.pk: str(r.other(user).pk) for r in contacts(user)}
    people = {}
    for policy_id, relation_id in Recipient.objects.filter(
        policy__preference__account=user, relation_id__in=eligible
    ).values_list("policy_id", "relation_id"):
        people.setdefault(policy_id, []).append(eligible[relation_id])
    result = []
    for row in rows:
        mode = row.policy.visibility
        ids = sorted(people.get(row.policy_id, [])) if mode == "SELECTED_CONTACTS" else []
        if mode == "SELECTED_CONTACTS" and not ids:
            mode = "PRIVATE"
        result.append(
            {"key": row.kind, "value": row.value, "access": {"visibility": mode, "recipients": ids}}
        )
    return page(result)


def shared(user, sid):
    pairs = contacts(user).filter(Q(low_id=sid) | Q(high_id=sid))
    if sid == user.pk or not pairs.exists():
        raise missing()
    rows = Preference.objects.filter(account_id=sid, policy__owner_id=sid).filter(
        Q(policy__visibility="CONTACTS")
        | Q(
            policy__visibility="SELECTED_CONTACTS",
            policy__in=Recipient.objects.filter(relation__in=pairs).values("policy_id"),
        )
    )
    rows = rows.filter(Exists(pairs))
    return page([{"key": row.kind, "value": row.value} for row in rows])


@transaction.atomic
def replace(user, data):
    owner = Account.objects.select_for_update().get(pk=user.pk)
    eligible = {str(r.other(owner).pk): r for r in contacts(owner)}
    prefs = []
    policies = []
    recipients = []
    for position, item in enumerate(data):
        if not isinstance(item, dict):
            raise Problem("Preferencia no válida.")
        require_fields(item, ["key", "value", "access"])
        kind, value = item["key"], item["value"]
        if (
            kind not in Preference.Kind.values
            or not isinstance(value, str)
            or not 0 < len(value.strip()) <= 200
        ):
            raise Problem("Elige una categoría y escribe entre 1 y 200 caracteres.")
        mode, relations = validate_access(owner, item["access"], eligible)
        policy = Policy(owner=owner, visibility=mode)
        policies.append(policy)
        recipients.extend(Recipient(policy=policy, relation=r) for r in relations)
        prefs.append(
            Preference(
                account=owner, kind=kind, value=value.strip(), policy=policy, position=position
            )
        )
    previous = Preference.objects.filter(account=owner)
    ids = list(previous.values_list("policy_id", flat=True))
    previous.delete()
    Policy.objects.filter(owner=owner, pk__in=ids).delete()
    Policy.objects.bulk_create(policies)
    Preference.objects.bulk_create(prefs)
    Recipient.objects.bulk_create(recipients)


def dispatch(request, user, data, sid):
    if user.role != "CLIENT":
        raise Problem("Solo para clientes.", 403, "FORBIDDEN")
    if sid:
        return shared(user, sid)
    if request.method == "PUT":
        return replace(user, data)
    return own(user)
