"""El proveedor real queda fuera del flujo local. Ninguna vista confirma pagos."""

import calendar
from dataclasses import dataclass
from uuid import UUID

from django.db import IntegrityError, transaction
from django.utils import timezone

from accounts.models import Account
from accounts.security import Problem

from .models import Checkout, PaymentEvent, Plan, Subscription

State = Subscription.State


def lock_customer(pk):
    user = Account.objects.select_for_update().filter(pk=pk).first()
    if not user or user.role != "CLIENT" or not user.is_active:
        raise Problem("Solo los clientes activos pueden gestionar planes.", 403, "FORBIDDEN")
    return user


def subscription(user):
    if user.role != "CLIENT":
        raise Problem("Esta cuenta no tiene suscripción.", 403, "FORBIDDEN")
    return Subscription.objects.select_related("plan").get(account=user)


def covered(sub, now):
    return (
        sub.plan.code == "PREMIUM"
        and sub.state in (State.ACTIVE, State.CANCELLED, State.PAST_DUE)
        and sub.covered_until is not None
        and sub.covered_until > now
    )


def effective_plan(user):
    sub = subscription(user)
    if covered(sub, timezone.now()) or sub.plan.code == "FREE":
        return sub.plan
    return Plan.objects.get(code="FREE")


def refresh(user):
    """Invocar con la fila de cuenta bloqueada. Las cuotas no dependen de esta escritura."""
    sub = subscription(user)
    if sub.plan.code == "PREMIUM" and not covered(sub, timezone.now()):
        sub.plan = Plan.objects.get(code="FREE")
        sub.state = State.PENDING_PAYMENT if open_order(user) else State.EXPIRED
        sub.save(update_fields=["plan", "state"])
    return sub


def open_order(user):
    return Checkout.objects.filter(account=user, cancelled_at=None, settled_at=None).first()


@transaction.atomic
def start_order(user, interval, key):
    owner = lock_customer(user.pk)
    if interval not in ("MONTH", "YEAR") or not key or len(key) > 100 or not key.strip():
        raise Problem("Elige un período e indica una clave de solicitud válida.")
    previous = Checkout.objects.filter(account=owner, idem_key=key).first()
    if previous:
        if previous.interval_code != interval:
            raise Problem("La solicitud ya corresponde a otro período.", 409, "KEY_CONFLICT")
        return previous
    sub = refresh(owner)
    if sub.plan.code == "PREMIUM" and sub.state == State.ACTIVE:
        raise Problem("PREMIUM ya está activo.", 409, "ALREADY_ACTIVE")
    if open_order(owner):
        raise Problem("Ya existe una solicitud pendiente.", 409, "PENDING_ORDER")
    plan = Plan.objects.get(code="PREMIUM")
    amount = plan.monthly_clp if interval == "MONTH" else plan.annual_clp
    order = Checkout.objects.create(
        account=owner, interval_code=interval, amount_clp=amount, idem_key=key
    )
    if sub.plan.code == "FREE":
        sub.state = State.PENDING_PAYMENT
        sub.save(update_fields=["state"])
    return order


@transaction.atomic
def cancel(user):
    owner = lock_customer(user.pk)
    sub = refresh(owner)
    order = open_order(owner)
    if order:
        order.cancelled_at = timezone.now()
        order.save(update_fields=["cancelled_at"])
        if sub.state == State.PENDING_PAYMENT:
            sub.state = State.EXPIRED if sub.covered_until else State.FREE
    elif sub.state in (State.ACTIVE, State.PAST_DUE):
        sub.state = State.CANCELLED
    elif sub.state != State.CANCELLED:
        raise Problem("No hay una renovación que cancelar.", 409, "NO_RENEWAL")
    sub.save(update_fields=["state"])
    return sub


def end_of_period(start, interval):
    year, month = divmod(start.year * 12 + start.month - 1 + (12 if interval == "YEAR" else 1), 12)
    day = min(start.day, calendar.monthrange(year, month + 1)[1])
    return start.replace(year=year, month=month + 1, day=day)


@dataclass(frozen=True)
class VerifiedPayment:
    checkout_id: UUID
    account_id: UUID
    amount: int
    currency: str
    provider: str
    reference: str
    event: str
    status: str


@transaction.atomic
def confirm_payment(payment):
    """Entrada interna después de verificar en el adaptador, nunca desde JSON de cliente."""
    owner = lock_customer(payment.account_id)
    order = (
        Checkout.objects.select_for_update().filter(pk=payment.checkout_id, account=owner).first()
    )
    if (
        not order
        or order.cancelled_at
        or payment.currency != "CLP"
        or payment.status != "PAID"
        or payment.amount != order.amount_clp
        or payment.amount <= 0
        or not payment.reference
        or not payment.event
        or not payment.provider
    ):
        raise Problem("El pago no coincide con una solicitud válida.", 409, "INVALID_PAYMENT")
    sub = refresh(owner)
    if order.settled_at:
        if PaymentEvent.objects.filter(
            checkout=order, provider=payment.provider, payment_ref=payment.reference
        ).exists():
            return sub
        raise Problem("La solicitud ya fue acreditada.", 409, "SETTLED")
    now = timezone.now()
    try:
        PaymentEvent.objects.create(
            checkout=order,
            provider=payment.provider,
            event_ref=payment.event,
            payment_ref=payment.reference,
            processed_at=now,
        )
    except IntegrityError as exc:
        raise Problem("La confirmación ya fue utilizada.", 409, "DUPLICATE_PAYMENT") from exc
    start = sub.covered_until if covered(sub, now) else now
    order.settled_at = now
    order.save(update_fields=["settled_at"])
    sub.plan = Plan.objects.get(code="PREMIUM")
    sub.state = State.ACTIVE
    sub.interval = order.interval_code
    sub.covered_until = end_of_period(start, sub.interval)
    sub.save()
    return sub


@transaction.atomic
def mark_past_due(user):
    sub = refresh(lock_customer(user.pk))
    if sub.state == State.ACTIVE:
        sub.state = State.PAST_DUE
        sub.save(update_fields=["state"])
    return sub
