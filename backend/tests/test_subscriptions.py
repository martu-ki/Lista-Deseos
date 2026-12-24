from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from datetime import UTC, datetime, timedelta
from threading import Barrier

import pytest
from django.core.management import CommandError, call_command
from django.db import connections
from django.test import Client
from django.utils import timezone

from accounts.models import Account, Policy, Relation
from accounts.security import Problem
from subscriptions.models import Checkout, PaymentEvent, Subscription
from subscriptions.quotas import require_feature
from subscriptions.services import (
    VerifiedPayment,
    cancel,
    confirm_payment,
    effective_plan,
    end_of_period,
    mark_past_due,
    start_order,
)
from wishes.models import Image, Wish, Wishlist

pytestmark = pytest.mark.django_db
BASE = "/api/v1/"
SUB = BASE + "me/subscription"
ACCESS = {"visibility": "PRIVATE", "recipients": []}


def customer(name="maria"):
    return Account.objects.create_user(
        username=name, email=name + "@example.org", verified_at=timezone.now()
    )


def browser(user):
    from accounts.models import LoginSession

    c = Client()
    c.force_login(user)
    session = c.session
    record = LoginSession.objects.create(
        account=user,
        verified_factor=False,
        version=user.auth_version,
        expires_at=session.get_expiry_date(),
    )
    session["login_id"] = str(record.pk)
    session.save()
    return c


def paid(order):
    return VerifiedPayment(
        order.pk,
        order.account_id,
        order.amount_clp,
        "CLP",
        "test",
        str(order.pk),
        str(order.pk),
        "PAID",
    )


def activate(user):
    return confirm_payment(paid(start_order(user, "MONTH", "first")))


def new_list(user):
    return Wishlist.objects.create(
        account=user, title="Regalos", policy=Policy.objects.create(owner=user)
    )


def test_catalog_and_registration(client):
    free, premium = client.get(BASE + "plans").json()["items"]
    assert [p["name"] for p in (free, premium)] == ["FREE", "PREMIUM"]
    assert [free[x] for x in ("lists", "wishes_per_list", "contacts", "images_per_wish")] == [
        1,
        20,
        15,
        1,
    ]
    assert [premium[x] for x in ("lists", "wishes_per_list", "contacts", "images_per_wish")] == [
        None,
        None,
        None,
        5,
    ]
    assert (premium["monthly_clp"], premium["annual_clp"]) == (1990, 19900)
    assert {"TOTP", "SESSIONS", "RECOVERY"} <= set(free["features"]) <= set(premium["features"])
    assert client.get(SUB).status_code == 401
    u = customer()
    assert browser(u).get(SUB).json()["state"] == "FREE"
    u.role = "ADMIN"
    u.save()
    assert browser(u).get(SUB).status_code in (401, 403)
    with pytest.raises(Problem):
        start_order(u, "YEAR", "key")


def test_pending_and_receipt(settings):
    u = customer()
    c = browser(u)

    def submit(interval, **extra):
        return c.post(
            BASE + "checkouts",
            {"interval": interval, **extra},
            content_type="application/json",
            HTTP_IDEMPOTENCY_KEY="attempt-1",
        )

    assert submit("YEAR", amount_clp=1).status_code == 400
    first = submit("YEAR")
    assert first.status_code == 201 and first.json()["amount_clp"] == 19900
    assert submit("YEAR").json() == first.json()
    assert submit("MONTH").status_code == 409
    sub = c.get(SUB).json()
    assert (
        sub["pending"] == first.json()
        and sub["plan"] == "FREE"
        and sub["state"] == "PENDING_PAYMENT"
    )
    order = Checkout.objects.get()
    settings.ALLOW_TEST_PAYMENTS = False
    with pytest.raises(CommandError):
        call_command("confirm_demo_payment", str(order.id))
    assert c.post(SUB + "/cancel", {}, content_type="application/json").json()["state"] == "FREE"
    with pytest.raises(Problem):
        confirm_payment(paid(order))
    assert u.plan == "FREE"


def test_confirm_once():
    user = customer()
    other = customer("luis")
    charge = paid(start_order(user, "YEAR", "annual"))
    for change in (
        {"account_id": other.pk},
        {"status": "PENDING"},
        {"amount": 1},
        {"currency": "USD"},
    ):
        with pytest.raises(Problem):
            confirm_payment(replace(charge, **change))
        assert user.plan == "FREE"
    until = confirm_payment(charge).covered_until
    assert confirm_payment(charge).covered_until == until
    assert confirm_payment(replace(charge, event="retry")).covered_until == until
    assert PaymentEvent.objects.count() == 1
    assert user.plan == "PREMIUM" and other.plan == "FREE"
    for feature in ["EVENTS", "CUSTOMIZATION", "REMINDERS", "HISTORY"]:
        require_feature(effective_plan(user), feature)
        with pytest.raises(Problem):
            require_feature(effective_plan(other), feature)
    second = paid(start_order(other, "YEAR", "annual"))
    with pytest.raises(Problem):
        confirm_payment(replace(second, reference=charge.reference))
    assert other.plan == "FREE"
    assert end_of_period(datetime(2028, 1, 31, tzinfo=UTC), "MONTH").day == 29
    assert end_of_period(datetime(2028, 2, 29, tzinfo=UTC), "YEAR").day == 28


def test_cancel_and_downgrade():
    u = customer()
    c = browser(u)
    sub = activate(u)
    parent = new_list(u)
    new_list(u)
    for n in range(30):
        Wish.objects.create(wishlist=parent, title=str(n))
    assert mark_past_due(u).state == "PAST_DUE" and u.plan == "PREMIUM"
    assert cancel(u).covered_until == sub.covered_until
    assert c.get(SUB).json()["state"] == "CANCELLED" and u.plan == "PREMIUM"
    Subscription.objects.filter(account=u).update(
        covered_until=timezone.now() - timedelta(seconds=1)
    )
    assert u.plan == "FREE"
    response = c.get(SUB).json()
    assert response["usage"]["wishes_per_list"] == 30
    assert response["state"] == "EXPIRED" and response["usage"]["lists"] == 2
    path = BASE + f"lists/{parent.pk}/wishes"
    blocked = c.post(path, {"title": "Otro"}, content_type="application/json")
    assert blocked.status_code == 409 and blocked.json()["code"] == "WISH_LIMIT_REACHED"
    assert Wish.objects.count() == 30
    item = Wish.objects.first()
    item.title = "Editado"
    item.save()
    Wish.objects.filter(pk__in=list(Wish.objects.values_list("pk", flat=True)[:11])).delete()
    assert c.post(path, {"title": "Nuevo"}, content_type="application/json").status_code == 201


def test_scope_and_images():
    u = customer()
    c = browser(u)

    def create(**values):
        return c.post(
            BASE + "lists",
            {"title": "Viaje", "access": ACCESS, **values},
            content_type="application/json",
        )

    assert create(event_date="2030-01-01").status_code == 403
    assert create().status_code == 201
    assert create().status_code == 409
    parent = Wishlist.objects.get()
    other = browser(customer("other"))
    assert (
        other.post(
            BASE + f"lists/{parent.pk}/wishes", {"title": "X"}, content_type="application/json"
        ).status_code
        == 404
    )
    item = Wish.objects.create(title="Un libro", wishlist=parent)

    def insert(i):
        Image.objects.create(wish=item, position=i, object_key=f"test-{i}.jpg")

    insert(1)
    with pytest.raises(Problem, match="imágenes"):
        insert(2)
    activate(u)
    for idx in range(2, 6):
        insert(idx)
    with pytest.raises(Problem, match="imágenes"):
        insert(6)
    second = Wish.objects.create(title="Otro", wishlist=parent)
    Image.objects.create(wish=second, position=1, object_key="other.jpg")
    assert c.get(SUB).json()["usage"]["images_per_wish"] == 5
    assert create(event_date="2030-01-01").status_code == 201


def test_contact_limits_on_both_sides():
    full = customer()

    def connect(sender, other):
        a, b = sorted((sender, other), key=lambda u: u.pk)
        return Relation.objects.create(low=a, high=b, sender=sender, state="ACCEPTED")

    for i in range(15):
        connect(full, customer(f"user{i}"))
    peer = customer("peer")
    activate(peer)
    for sender, recipient in [(peer, full), (full, peer)]:
        with pytest.raises(Problem) as err:
            connect(sender, recipient)
        assert err.value.code == "CONTACT_LIMIT_REACHED"
    assert browser(full).get(SUB).json()["usage"]["contacts"] == 15
    activate(full)
    connect(peer, full)


@pytest.mark.django_db(transaction=True)
def test_last_slot_concurrent():
    u = customer()
    parent = new_list(u)
    for n in range(19):
        Wish.objects.create(wishlist=parent, title=str(n))
    barrier = Barrier(2)

    def attempt(number):
        try:
            c = browser(u)
            barrier.wait(timeout=8)
            return c.post(
                BASE + f"lists/{parent.pk}/wishes",
                {"title": str(number)},
                content_type="application/json",
            ).status_code
        finally:
            connections.close_all()

    with ThreadPoolExecutor(max_workers=2) as pool:
        assert sorted(pool.map(attempt, [20, 21])) == [201, 409]
    assert Wish.objects.count() == 20


def test_demo_command_and_renewal(settings):
    user = customer()
    order = start_order(user, "MONTH", "order1")
    settings.ALLOW_TEST_PAYMENTS = True
    settings.DEBUG = False
    with pytest.raises(CommandError):
        call_command("confirm_demo_payment", str(order.pk))
    settings.DEBUG = True
    call_command("confirm_demo_payment", str(order.pk))
    current = cancel(user)
    assert current.plan.code == "PREMIUM"
    renewal = start_order(user, "YEAR", "order2")
    renewed = confirm_payment(paid(renewal))
    assert renewed.covered_until == end_of_period(current.covered_until, "YEAR")
    assert renewed.state == "ACTIVE"
    assert Checkout.objects.get(pk=order.pk).settled_at
