from uuid import uuid4

import pytest
from test_subscriptions import BASE, browser, customer, new_list

from accounts.models import Block, Recipient, Relation
from wishes.models import Wish

pytestmark = pytest.mark.django_db
CONTACTS = BASE + "contacts"
JSON = "application/json"


def send(c, user):
    return c.post(CONTACTS, {"user_id": str(user.pk)}, content_type=JSON)


def act(c, rid, action):
    return c.patch(CONTACTS + "/" + rid, {"action": action}, content_type=JSON)


def resolve(c, **data):
    return c.post(CONTACTS + "/resolve", data, content_type=JSON)


def test_discovery_and_consent():
    a, b = customer(), customer("lucia")
    c, d = browser(a), browser(b)
    token = c.get(BASE + "me/qr").json()["qr_token"]
    assert token.startswith("LD1:") and len(token) == 80
    assert a.email not in token and a.username not in token
    result = resolve(d, qr_token=token).json()
    assert result == resolve(d, username="@maria").json()
    assert set(result) == {"id", "username", "display_name"}
    assert resolve(d, qr_token=token + "x").status_code == 404
    assert resolve(d, qr_token=token, username="maria").status_code == 400
    assert not Relation.objects.exists()
    assert send(c, a).status_code == 400
    pending = send(c, b)
    assert pending.status_code == 201
    rid = pending.json()["id"]
    assert send(c, b).status_code == 409 and send(d, a).status_code == 409
    assert act(c, rid, "ACCEPT").status_code == 403
    assert act(d, rid, "CANCEL").status_code == 403
    assert act(browser(customer("otro")), rid, "ACCEPT").status_code == 404
    assert act(d, rid, "REJECT").json()["state"] == "REJECTED"
    again = send(c, b).json()["id"]
    assert act(d, rid, "ACCEPT").status_code == 404
    assert act(c, again, "CANCEL").json()["state"] == "CANCELLED"
    assert not d.get(CONTACTS).json()["items"]


def test_visibility_and_removal():
    a, b = customer(), customer("lucia")
    c, d = browser(a), browser(b)
    shared = new_list(a)
    shared.policy.visibility = "CONTACTS"
    shared.policy.save()
    Wish.objects.create(wishlist=shared, title="Libro")
    path = BASE + f"lists/{shared.pk}/wishes"
    rid = send(c, b).json()["id"]
    assert d.get(path).status_code == 404
    assert act(d, rid, "ACCEPT").json()["state"] == "ACCEPTED"
    assert d.get(path).json()["items"][0]["title"] == "Libro"
    assert d.get(CONTACTS).json()["items"][0]["peer"]["username"] == a.username
    policy = shared.policy
    policy.visibility = "SELECTED_CONTACTS"
    policy.save()
    policy.relations.add(Relation.objects.get())
    assert d.get(path).status_code == 200
    assert act(d, rid, "REMOVE").json()["state"] == "REMOVED"
    assert not Recipient.objects.exists()
    assert d.get(path).status_code == 404
    again = send(d, a).json()["id"]
    assert act(c, again, "ACCEPT").status_code == 200
    assert d.get(path).status_code == 404
    assert act(c, again, "BLOCK").json()["state"] == "BLOCKED"
    assert not d.get(CONTACTS).json()["items"]


def test_direct_block():
    a, b = customer(), customer("lucia")
    c, d = browser(a), browser(b)
    for _ in range(2):
        assert c.post(BASE + "blocks", {"user_id": str(b.pk)}, content_type=JSON).status_code == 204
    assert Block.objects.count() == 1
    rid = c.get(CONTACTS).json()["items"][0]["id"]
    assert send(d, a).status_code == 404
    assert resolve(d, username=a.username).status_code == 404
    assert act(d, rid, "UNBLOCK").status_code == 404
    assert act(c, rid, "UNBLOCK").json()["state"] == "REMOVED"
    assert not Block.objects.exists()
    assert send(d, a).status_code == 201


def test_invalid_targets_and_limits():
    a, b = customer(), customer("lucia")
    c, d = browser(a), browser(b)
    for key, value in [("role", "ADMIN"), ("is_active", False), ("verified_at", None)]:
        previous = getattr(b, key)
        setattr(b, key, value)
        b.save()
        assert resolve(c, username=b.username).status_code == 404
        assert send(c, b).status_code == 404
        setattr(b, key, previous)
        b.save()
    assert c.post(CONTACTS, {"user_id": str(uuid4())}, content_type=JSON).status_code == 404
    for i in range(15):
        lo, hi = sorted((a, customer("friend" + str(i))), key=lambda u: u.pk)
        Relation.objects.create(low=lo, high=hi, sender=a, state="ACCEPTED")
    rid = send(c, b).json()["id"]
    assert act(d, rid, "ACCEPT").json()["code"] == "CONTACT_LIMIT_REACHED"
    assert Relation.objects.get(pk=rid).state == "PENDING"


@pytest.mark.django_db(transaction=True)
def test_simultaneous_crossed_requests():
    from concurrent.futures import ThreadPoolExecutor
    from threading import Barrier

    from django.db import connections

    a, b = customer(), customer("lucia")
    barrier = Barrier(2)

    def submit(c, other):
        try:
            barrier.wait(timeout=10)
            return send(c, other).status_code
        finally:
            connections.close_all()

    c, d = browser(a), browser(b)
    with ThreadPoolExecutor(max_workers=2) as pool:
        futures = [pool.submit(submit, c, b), pool.submit(submit, d, a)]
        assert sorted(f.result(timeout=20) for f in futures) == [201, 409]
    assert Relation.objects.filter(state="PENDING").count() == 1
