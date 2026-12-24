from django.db import transaction

from accounts.security import Problem

from .models import Plan
from .quotas import usage
from .services import cancel, lock_customer, open_order, refresh, start_order


def describe(plan):
    return {
        "name": plan.code,
        "monthly_clp": plan.monthly_clp,
        "annual_clp": plan.annual_clp,
        "lists": plan.list_limit,
        "contacts": plan.contact_limit,
        "wishes_per_list": plan.wish_limit,
        "images_per_wish": plan.image_limit,
        "features": plan.features,
    }


def catalog():
    return {
        "items": [describe(plan) for plan in Plan.objects.order_by("monthly_clp")],
        "next_cursor": None,
    }


def receipt(order):
    return {
        "id": order.pk,
        "interval": order.interval_code,
        "amount_clp": order.amount_clp,
        "status": "SETTLED"
        if order.settled_at
        else "CANCELLED"
        if order.cancelled_at
        else "PENDING_PAYMENT",
    }


@transaction.atomic
def dispatch(request, user, route, data):
    owner = lock_customer(user.pk)
    if route == "checkouts":
        if set(data) != {"interval"}:
            raise Problem("Indica únicamente el período de contratación.")
        order = start_order(owner, data["interval"], request.headers.get("Idempotency-Key"))
        return receipt(order)
    if data:
        raise Problem("No se admiten parámetros.")
    sub = cancel(owner) if route.endswith("cancel") else refresh(owner)
    order = open_order(owner)
    result = {
        "plan": sub.plan.code,
        "state": sub.state,
        "limits": describe(sub.plan),
        "usage": usage(owner),
    }
    if sub.covered_until:
        result["covered_until"] = sub.covered_until.isoformat()
        result["interval"] = sub.interval
    if order:
        result["pending"] = receipt(order)
    return result
