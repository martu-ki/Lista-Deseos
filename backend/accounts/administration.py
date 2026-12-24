"""Administración de clientes con segundo factor y auditoría transaccional."""

from uuid import UUID

from django.core import signing
from django.db import transaction
from django.db.models import Q
from django.utils import timezone
from django.utils.dateparse import parse_datetime

from subscriptions.models import Subscription
from subscriptions.services import covered, open_order, subscription

from .models import Account, Audit, Report
from .profiles import missing, require_fields
from .security import Problem, current, limit, revoke


def record(actor, action, target, reason=""):
    Audit.objects.create(actor=actor, action=action, target=str(target), reason=reason)


def denied(request, route):
    actor = getattr(request, "user", None)
    record(actor if actor and actor.is_authenticated else None, "ACCESS_DENIED", route)


def authorize(request, route):
    try:
        actor = current(request)
        if actor.role != "ADMIN":
            raise Problem("Acceso denegado.", 403, "FORBIDDEN")
        return actor
    except Problem:
        denied(request, route)
        raise


def clients():
    return Account.objects.filter(role="CLIENT")


def reason(data):
    value = data["reason"]
    if not isinstance(value, str) or not 1 <= len(value.strip()) <= 500:
        raise Problem("Escribe un motivo de entre 1 y 500 caracteres.")
    return value.strip()


def conflict():
    return Problem("El estado cambió. Actualiza el panel.", 409, "STATE_CONFLICT")


def page(request, rows, serialize, field="created_at"):
    params = request.GET
    scope = [request.path, params.get("q", ""), params.get("state", "")]
    if "cursor" in params:
        try:
            source, instant, identifier = signing.loads(params["cursor"], salt="admin-page")
            date = parse_datetime(instant)
            if source != scope or not date:
                raise ValueError
            rows = rows.filter(
                Q(**{field + "__lt": date}) | Q(**{field: date, "pk__lt": UUID(identifier)})
            )
        except (signing.BadSignature, ValueError, TypeError) as exc:
            raise Problem("Página no válida.") from exc
    results = list(rows.order_by("-" + field, "-pk")[:26])
    cursor = None
    if len(results) > 25:
        last = results[24]
        cursor = signing.dumps(
            [scope, getattr(last, field).isoformat(), str(last.pk)], salt="admin-page"
        )
    return {"items": [serialize(item) for item in results[:25]], "next_cursor": cursor}


def stats():
    return {
        "users": clients().count(),
        "active_subscriptions": Subscription.objects.filter(
            account__role="CLIENT",
            plan__code="PREMIUM",
            state__in=["ACTIVE", "PAST_DUE", "CANCELLED"],
            covered_until__gt=timezone.now(),
        ).count(),
        "open_reports": Report.objects.exclude(status="CLOSED").count(),
    }


def summary(user):
    state = "SUSPENDED" if not user.is_active else ("ACTIVE" if user.verified_at else "PENDING")
    return {"id": user.pk, "username": user.username, "state": state}


def users(request):
    rows = clients().only("id", "username", "date_joined", "is_active", "verified_at")
    term = request.GET.get("q", "").strip().removeprefix("@")
    if len(term) > 50:
        raise Problem("Búsqueda demasiado larga.")
    if term:
        match = Q(username__icontains=term)
        try:
            match |= Q(pk=UUID(term))
        except ValueError:
            pass
        rows = rows.filter(match)
    state = request.GET.get("state", "")
    filters = {
        "ACTIVE": Q(is_active=True, verified_at__isnull=False),
        "PENDING": Q(is_active=True, verified_at__isnull=True),
        "SUSPENDED": Q(is_active=False),
    }
    if state:
        if state not in filters:
            raise Problem("Estado no válido.")
        rows = rows.filter(filters[state])
    return page(request, rows, summary, "date_joined")


def plan(sid):
    user = clients().only("id", "role").filter(pk=sid).first()
    if not user:
        raise missing()
    sub = subscription(user)
    active = covered(sub, timezone.now())
    state = sub.state
    if not active and sub.plan.code == "PREMIUM":
        state = "PENDING_PAYMENT" if open_order(user) else "EXPIRED"
    result = {"plan": "PREMIUM" if active else "FREE", "state": state}
    if sub.covered_until:
        result["covered_until"] = sub.covered_until
    if sub.interval:
        result["interval"] = sub.interval
    return result


@transaction.atomic
def set_status(actor, sid, data, suspend):
    require_fields(data, ["reason"] if suspend else [])
    why = reason(data) if suspend else ""
    user = (
        clients().select_for_update().only("id", "is_active", "auth_version").filter(pk=sid).first()
    )
    if not user:
        raise missing()
    if user.is_active != suspend:
        raise conflict()
    user.is_active = not suspend
    user.save(update_fields=["is_active"])
    if suspend:
        revoke(user)
    record(actor, "SUSPEND" if suspend else "REACTIVATE", user.pk, why)


def report_info(item):
    return {"id": item.pk, "user_id": item.subject_id, "reason": item.reason, "status": item.status}


def submit(actor, data):
    if actor.role != "CLIENT":
        raise Problem("Solo para clientes.", 403, "FORBIDDEN")
    require_fields(data, ["user_id", "reason"])
    why = reason(data)
    try:
        target = UUID(str(data["user_id"]))
    except ValueError as exc:
        raise Problem("Identificador no válido.") from exc
    if target == actor.pk:
        raise Problem("No puedes reportarte.")
    limit("reports", str(actor.pk), 10)
    if not clients().filter(pk=target, is_active=True, verified_at__isnull=False).exists():
        raise missing()
    return report_info(Report.objects.create(reporter=actor, subject_id=target, reason=why))


@transaction.atomic
def resolve(actor, sid, data):
    require_fields(data, ["status"])
    state = data["status"]
    if state not in ("REVIEWING", "CLOSED"):
        raise Problem("Estado no válido.")
    item = Report.objects.select_for_update().filter(pk=sid).first()
    if not item:
        raise missing()
    if item.status == "CLOSED" or item.status == state:
        raise conflict()
    item.status = state
    item.save(update_fields=["status"])
    record(actor, "REPORT_" + state, item.pk)
    return report_info(item)


def audit_info(item):
    result = {
        "id": item.pk,
        "action": item.action,
        "target": item.target,
        "created_at": item.created_at,
    }
    if item.actor_id:
        result["actor_id"] = item.actor_id
    if item.reason:
        result["reason"] = item.reason
    return result


def dispatch(request, actor, route, data, sid):
    if route == "admin/session":
        return {"role": "ADMIN"}
    if route == "admin/stats":
        return stats()
    if route == "admin/users":
        return users(request)
    if route.endswith("/subscription"):
        return plan(sid)
    if route.endswith(("/suspend", "/reactivate")):
        return set_status(actor, sid, data, route.endswith("/suspend"))
    if route == "admin/reports":
        return page(request, Report.objects.all(), report_info)
    if route == "admin/reports/<uuid:sid>":
        return resolve(actor, sid, data)
    if route == "admin/audit":
        return page(request, Audit.objects.all(), audit_info)
    raise missing()
