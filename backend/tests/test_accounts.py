import re
from datetime import timedelta
from unittest.mock import patch

import pyotp
import pytest
from django.core import mail
from django.core.cache import cache
from django.test import Client
from django.utils import timezone

from accounts.models import Account, Factor, RecoveryCode

pytestmark = pytest.mark.django_db
credentials = {"email": "test@example.org", "password": "Un-libro-azul-8291"}


@pytest.fixture(autouse=True)
def reset_limits():
    cache.clear()


def post(c, path, **data):
    return c.post("/api/v1/" + path, data, content_type="application/json")


def signup(c):
    result = post(c, "auth/register", username="marti", role="ADMIN", plan="PREMIUM", **credentials)
    assert result.status_code == 204
    return re.search(r"#verify=(\S+)", mail.outbox[-1].body).group(1)


def verified(c):
    assert post(c, "auth/verify-email", token=signup(c)).status_code == 204
    return Account.objects.get()


def test_client_flow(client):
    token = signup(client)
    user = Account.objects.get()
    assert user.role == "CLIENT" and user.plan == "FREE" and user.password.startswith("argon2")
    assert post(client, "auth/login", **credentials).status_code == 403
    with patch("django.core.signing.time.time", return_value=timezone.now().timestamp() + 86500):
        assert post(client, "auth/verify-email", token=token).status_code == 400
    assert post(client, "auth/verify-email", token=token).status_code == 204
    assert post(client, "auth/verify-email", token=token).status_code == 400
    assert post(client, "auth/login", **credentials).json()["state"] == "AUTHENTICATED"
    assert client.get("/api/v1/me").json()["role"] == "CLIENT"
    assert client.get("/api/v1/admin/session").status_code == 403
    cookie = client.cookies["sessionid"].value
    assert post(client, "auth/logout").status_code == 204
    client.cookies["sessionid"] = cookie
    assert client.get("/api/v1/me").status_code == 401
    Account.objects.update(is_active=False)
    assert post(client, "auth/login", **credentials).status_code == 401


def enroll(c, challenge):
    secret = post(c, "auth/totp/enroll", challenge=challenge).json()["secret"]
    result = post(c, "auth/totp/confirm", challenge=challenge, code=pyotp.TOTP(secret).now())
    codes = result.json()["codes"]
    assert len(set(codes)) == 10
    assert secret not in Factor.objects.get().secret
    assert not RecoveryCode.objects.filter(digest__in=codes).exists()
    assert c.get("/api/v1/me").status_code == 401
    return secret, codes


def test_admin(client):
    verified(client)
    Account.objects.update(role="ADMIN")
    first = post(client, "auth/login", **credentials).json()
    assert first["state"] == "ENROLL_REQUIRED"
    assert client.get("/api/v1/admin/session").status_code == 401
    secret, _ = enroll(client, first["challenge"])
    step = post(client, "auth/login", **credentials).json()["challenge"]
    assert post(client, "auth/totp/verify", challenge=step, code="bad").status_code == 400
    assert client.get("/api/v1/me").status_code == 401
    future = timezone.now() + timedelta(seconds=30)
    assert (
        post(
            client, "auth/totp/verify", challenge=step, code=pyotp.TOTP(secret).at(future)
        ).status_code
        == 200
    )
    assert client.get("/api/v1/admin/session").json()["role"] == "ADMIN"


def test_recovery(client):
    verified(client)
    post(client, "auth/login", **credentials)
    start = post(client, "me/totp/start", **credentials).json()
    _, codes = enroll(client, start["challenge"])
    step = post(client, "auth/login", **credentials).json()["challenge"]
    result = post(client, "auth/recover", challenge=step, code=codes[0])
    assert result.json()["state"] == "ENROLL_REQUIRED"
    new = post(client, "auth/login", **credentials).json()["challenge"]
    assert post(client, "auth/recover", challenge=new, code=codes[0]).status_code == 400


def test_csrf_and_limits():
    c = Client(enforce_csrf_checks=True)
    assert post(c, "auth/login", **credentials).status_code == 403
    csrf = c.get("/api/v1/auth/csrf").json()["csrfToken"]
    for status in [204, 204, 204, 429]:
        assert (
            c.post(
                "/api/v1/auth/resend",
                {"email": "none@example.org"},
                content_type="application/json",
                HTTP_X_CSRFTOKEN=csrf,
            ).status_code
            == status
        )


def test_sessions(client):
    verified(client)
    other = Client()
    for c in (client, other):
        post(c, "auth/login", **credentials)
    sessions = client.get("/api/v1/sessions").json()["items"]
    sid = next(s["id"] for s in sessions if not s["current"])
    assert client.delete("/api/v1/sessions/" + sid).status_code == 204
    assert other.get("/api/v1/me").status_code == 401


def test_disable_requires_fresh_code(client, django_capture_on_commit_callbacks):
    verified(client)
    post(client, "auth/login", **credentials)
    start = post(client, "me/totp/start", **credentials).json()
    secret, _ = enroll(client, start["challenge"])
    step = post(client, "auth/login", **credentials).json()["challenge"]
    future = timezone.now() + timedelta(seconds=30)
    code = pyotp.TOTP(secret).at(future)
    assert post(client, "auth/totp/verify", challenge=step, code=code).status_code == 200
    action = post(client, "me/reauth", **credentials).json()["challenge"]
    assert post(client, "me/totp/disable", challenge=action, code=code).status_code == 400
    with (
        patch("accounts.security.time.time", return_value=future.timestamp() + 30),
        django_capture_on_commit_callbacks(execute=True),
    ):
        fresh = pyotp.TOTP(secret).at(future + timedelta(seconds=30))
        assert post(client, "me/totp/disable", challenge=action, code=fresh).status_code == 204
    assert not Factor.objects.exists()
    assert mail.outbox[-1].subject == "Cambio de seguridad"
    assert client.get("/api/v1/me").status_code == 401
