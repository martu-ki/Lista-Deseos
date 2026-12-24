from unittest.mock import patch

import pytest
from django.test import Client
from django.utils import timezone
from test_subscriptions import BASE, activate, browser, customer

from accounts.models import Account, Audit, Challenge, LoginSession, Report

pytestmark = pytest.mark.django_db
ADMIN = BASE + "admin/"
JSON = "application/json"


def staff():
    u = Account.objects.create_user(
        username="soporte", email="soporte@example.org", role="ADMIN", verified_at=timezone.now()
    )
    c = browser(u)
    LoginSession.objects.filter(account=u).update(verified_factor=True)
    return u, c


def test_gate_and_immutable_audit(client):
    u, c = staff()
    user = customer()
    other = browser(user)
    for path in ["stats", "users", "session", "reports", "audit", f"users/{user.pk}/subscription"]:
        assert other.get(ADMIN + path).status_code == 403
    assert Audit.objects.filter(actor=user, action="ACCESS_DENIED").count() == 6
    assert client.get(ADMIN + "stats").status_code == 401
    assert browser(u).get(ADMIN + "users").status_code == 401
    assert (
        other.post(
            ADMIN + f"users/{user.pk}/suspend", {"reason": "test"}, content_type=JSON
        ).status_code
        == 403
    )
    assert c.delete(ADMIN + "audit").status_code == 405
    assert c.post(ADMIN + "users", {"role": "ADMIN"}, content_type=JSON).status_code == 405
    assert (
        c.post(ADMIN + f"users/{u.pk}/suspend", {"reason": "test"}, content_type=JSON).status_code
        == 404
    )
    csrf = Client(enforce_csrf_checks=True)
    csrf.cookies = c.cookies
    assert (
        csrf.post(
            ADMIN + f"users/{user.pk}/suspend", {"reason": "test"}, content_type=JSON
        ).status_code
        == 403
    )
    assert Account.objects.get(pk=user.pk).is_active
    assert c.get(ADMIN + "audit").json()["items"]


def test_suspend_revoke_and_reactivate():
    admin, c = staff()
    user = customer()
    session = browser(user)
    Challenge.objects.create(account=user, version=0, purpose="login", expires_at=timezone.now())
    path = ADMIN + f"users/{user.pk}/"
    for data in [{}, {"reason": "  "}, {"reason": "x", "role": "ADMIN"}]:
        assert c.post(path + "suspend", data, content_type=JSON).status_code == 400
    assert session.get(BASE + "me").status_code == 200
    with (
        patch("accounts.administration.record", side_effect=RuntimeError),
        pytest.raises(RuntimeError),
    ):
        c.post(path + "suspend", {"reason": "prueba"}, content_type=JSON)
    assert Account.objects.get(pk=user.pk).is_active
    assert c.post(path + "suspend", {"reason": "abuso"}, content_type=JSON).status_code == 204
    assert not LoginSession.objects.filter(account=user).exists()
    assert not Challenge.objects.filter(account=user).exists()
    assert Audit.objects.get(actor=admin, action="SUSPEND").reason == "abuso"
    assert c.get(ADMIN + "users").json()["items"][0]["state"] == "SUSPENDED"
    assert session.get(BASE + "me").status_code == 401
    assert c.post(path + "reactivate", {}, content_type=JSON).status_code == 204
    assert session.get(BASE + "me").status_code == 401
    assert c.post(path + "reactivate", {}, content_type=JSON).status_code == 409
    assert Audit.objects.filter(actor=admin, action="REACTIVATE").count() == 1


def test_minimal_users_and_plans():
    _, c = staff()
    u = customer()
    activate(u)
    assert c.get(ADMIN + "stats").json() == {
        "users": 1,
        "active_subscriptions": 1,
        "open_reports": 0,
    }
    assert c.get(ADMIN + "users?q=@maria").json()["items"] == [
        {"id": str(u.pk), "username": "maria", "state": "ACTIVE"}
    ]
    sub = c.get(ADMIN + f"users/{u.pk}/subscription").json()
    assert sub["plan"] == "PREMIUM"
    assert set(sub) <= {"plan", "state", "interval", "covered_until"}
    Account.objects.filter(pk=u.pk).update(verified_at=None)
    assert c.get(ADMIN + "users?state=PENDING").json()["items"][0]["state"] == "PENDING"
    for i in range(26):
        customer("user" + str(i))
    first = c.get(ADMIN + "users?q=user").json()
    assert len(first["items"]) == 25
    second = c.get(ADMIN + "users", {"q": "user", "cursor": first["next_cursor"]}).json()
    assert len(second["items"]) == 1 and second["items"][0] not in first["items"]
    assert c.get(ADMIN + "users", {"cursor": first["next_cursor"]}).status_code == 400


def test_reports():
    _, c = staff()
    a, b = customer(), customer("lucia")
    reporter = browser(a)
    for who, why in [(a, "test"), (b, " ")]:
        assert (
            reporter.post(
                BASE + "reports", {"user_id": str(who.pk), "reason": why}, content_type=JSON
            ).status_code
            == 400
        )
    result = reporter.post(
        BASE + "reports", {"user_id": str(b.pk), "reason": "Spam"}, content_type=JSON
    )
    assert result.status_code == 201
    assert set(result.json()) == {"id", "user_id", "status", "reason"}
    assert Report.objects.get().reporter == a
    path = ADMIN + "reports/" + result.json()["id"]
    assert reporter.patch(path, {"status": "CLOSED"}, content_type=JSON).status_code == 403
    assert c.get(ADMIN + "stats").json()["open_reports"] == 1
    for status in ("REVIEWING", "CLOSED"):
        assert c.patch(path, {"status": status}, content_type=JSON).json()["status"] == status
    assert c.patch(path, {"status": "REVIEWING"}, content_type=JSON).status_code == 409
    assert c.get(ADMIN + "stats").json()["open_reports"] == 0
    assert (
        Audit.objects.filter(actor__role="ADMIN", target=str(Report.objects.get().pk)).count() == 2
    )


def test_internal_creation_and_totp(client, mailoutbox):
    import re
    from datetime import timedelta

    import pyotp
    from django.core.management import call_command
    from test_accounts import enroll, post

    credentials = {"email": "internal@example.org", "password": "Llave-Luna-Interna-548!"}
    with (
        patch("builtins.input", side_effect=["equipo", credentials["email"]]),
        patch(
            "accounts.management.commands.create_admin.getpass",
            return_value=credentials["password"],
        ),
    ):
        call_command("create_admin")
    account = Account.objects.get()
    assert account.role == "ADMIN" and not account.verified_at
    assert Audit.objects.get(action="ADMIN_CREATED").target == str(account.pk)
    assert post(client, "auth/login", **credentials).status_code == 403
    token = re.search(r"#verify=(\S+)", mailoutbox[-1].body).group(1)
    assert post(client, "auth/verify-email", token=token).status_code == 204
    step = post(client, "auth/login", **credentials).json()
    assert step["state"] == "ENROLL_REQUIRED"
    secret, _ = enroll(client, step["challenge"])
    assert client.get(ADMIN + "stats").status_code == 401
    challenge = post(client, "auth/login", **credentials).json()["challenge"]
    code = pyotp.TOTP(secret).at(timezone.now() + timedelta(seconds=30))
    assert post(client, "auth/totp/verify", challenge=challenge, code=code).status_code == 200
    assert client.get(ADMIN + "stats").status_code == 200
