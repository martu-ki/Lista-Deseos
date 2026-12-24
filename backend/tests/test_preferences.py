import pytest
from test_subscriptions import BASE, browser, customer, new_list

from accounts.models import Block, Policy, Preference, Recipient, Relation

pytestmark = pytest.mark.django_db
ME = BASE + "me/preferences"


def link(owner, peer):
    low, high = sorted([owner, peer], key=lambda x: x.pk)
    return Relation.objects.create(low=low, high=high, sender=owner, state="ACCEPTED")


def pref(kind, value, visibility="CONTACTS", peers=()):
    return {
        "key": kind,
        "value": value,
        "access": {"visibility": visibility, "recipients": [str(p.pk) for p in peers]},
    }


def store(c, values):
    return c.put(ME, values, content_type="application/json")


def test_preferences_visibility():
    owner, ana, luis = customer(), customer("ana"), customer("luis")
    c, a, b = browser(owner), browser(ana), browser(luis)
    shared = BASE + f"users/{owner.pk}/preferences"
    assert c.get(ME).json()["items"] == []
    values = [
        pref("COLOR", "Azul"),
        pref("SIZE", "M", "PRIVATE"),
        pref("TYPE", "Camiseta"),
        pref("STYLE", "Casual"),
    ]
    assert store(c, values).status_code == 204
    assert c.get(ME).json()["items"] == values
    assert a.get(shared).status_code == 404
    link(owner, ana)
    link(owner, luis)
    visible = [{"key": v["key"], "value": v["value"]} for v in values if v["key"] != "SIZE"]
    assert a.get(shared).json()["items"] == visible
    values[1] = pref("SIZE", "M", "SELECTED_CONTACTS", [ana])
    values.append(pref("SIZE", "Calzado 40", "PRIVATE"))
    assert store(c, values).status_code == 204
    assert b.get(shared).json()["items"] == visible
    assert {"key": "SIZE", "value": "M"} in a.get(shared).json()["items"]
    assert len(a.get(shared).json()["items"]) == 4
    assert c.get(ME).json()["items"] == values


def test_revocation_and_separate_policies():
    owner, ana = customer(), customer("ana")
    c, a = browser(owner), browser(ana)
    shared = BASE + f"users/{owner.pk}/preferences"
    pair = link(owner, ana)
    wishlist = new_list(owner)
    wishlist.policy.visibility = "SELECTED_CONTACTS"
    wishlist.policy.save()
    wishlist.policy.relations.add(pair)
    assert store(c, [pref("SIZE", "S", "SELECTED_CONTACTS", [ana])]).status_code == 204
    assert a.get(shared).json()["items"]
    assert store(c, []).status_code == 204
    assert not Preference.objects.exists()
    assert Policy.objects.filter(pk=wishlist.policy_id).exists()
    assert Recipient.objects.filter(policy=wishlist.policy).exists()
    assert store(c, [pref("SIZE", "S", "SELECTED_CONTACTS", [ana])]).status_code == 204
    assert (
        a.patch(
            BASE + f"contacts/{pair.pk}", {"action": "REMOVE"}, content_type="application/json"
        ).status_code
        == 200
    )
    assert a.get(shared).status_code == 404
    assert c.get(ME).json()["items"] == [pref("SIZE", "S", "PRIVATE")]
    pair.state = "ACCEPTED"
    pair.save()
    assert a.get(shared).json()["items"] == []
    assert store(c, [pref("COLOR", "Verde")]).status_code == 204
    Block.objects.create(blocker=ana, blocked=owner)
    assert a.get(shared).status_code == 404


def test_invalid_replacement_is_atomic(client):
    u, other = customer(), customer("lucia")
    c = browser(u)
    assert client.get(ME).status_code == 401
    original = [pref("STYLE", "Clásico")]
    assert store(c, original).status_code == 204
    for invalid in [
        pref("SIZE", " "),
        pref("OTHER", "Azul"),
        pref("TYPE", "x", "SELECTED_CONTACTS", [other]),
        pref("TYPE", "x", "SELECTED_CONTACTS"),
        pref("COLOR", "x", "PRIVATE", [other]),
        None,
        {},
        pref("STYLE", "x" * 201),
    ]:
        assert store(c, [pref("COLOR", "Rojo"), invalid]).status_code == 400
        assert c.get(ME).json()["items"] == original
    assert store(c, {}).status_code == 400
    assert Preference.objects.count() == 1
    assert Policy.objects.filter(owner=u).count() == 1
    assert (
        browser(other)
        .put(BASE + f"users/{u.pk}/preferences", [], content_type="application/json")
        .status_code
        == 405
    )


def test_admin_cannot_read_or_change_preferences():
    from accounts.models import LoginSession

    admin = customer("administrator")
    admin.role = "ADMIN"
    admin.save()
    c = browser(admin)
    LoginSession.objects.filter(account=admin).update(verified_factor=True)
    assert c.get(ME).status_code == 403
    assert store(c, []).status_code == 403
    assert c.get(BASE + f"users/{customer().pk}/preferences").status_code == 403
