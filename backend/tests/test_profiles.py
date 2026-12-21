import io
from datetime import timedelta

import pytest
from django.core import mail
from django.core.cache import cache
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import Client
from django.utils import timezone
from PIL import Image

from accounts.models import Account, Block, Challenge, Factor, LoginSession, Relation
from accounts.security import cipher

pytestmark = pytest.mark.django_db
BASE = "/api/v1/"
ME = BASE + "me"
PWD = "Un-libro-azul-8291"
DATA = {
    "username": "marina",
    "display_name": "Marina Vega",
    "phone": "+56 9 1234 5678",
    "birthday": "1996-03-24",
}


@pytest.fixture(autouse=True)
def setup(settings, tmp_path):
    settings.MEDIA_ROOT = tmp_path
    cache.clear()


def login(account):
    client = Client()
    response = client.post(
        BASE + "auth/login",
        {"email": account.email, "password": PWD},
        content_type="application/json",
    )
    assert response.json()["state"] == "AUTHENTICATED"
    return client


def member(name):
    account = Account.objects.create_user(
        username=name, email=name + "@example.org", password=PWD, verified_at=timezone.now()
    )
    return account, login(account)


def connect(owner, other):
    low, high = sorted([owner, other], key=lambda u: u.pk)
    return Relation.objects.create(low=low, high=high, sender=owner, state="ACCEPTED")


def put(c, data, path=ME):
    return c.put(path, data, content_type="application/json")


def picture():
    buf = io.BytesIO()
    Image.new("RGB", (160, 220), "orange").save(buf, "PNG")
    return SimpleUploadedFile("avatar.png", buf.getvalue(), "image/png")


def test_edit(client):
    owner, c = member("ana")
    assert client.get(ME).status_code == 401
    assert put(c, DATA).status_code == 200
    assert DATA.items() <= c.get(ME).json().items()
    assert put(c, {**DATA, "phone": "mal"}).status_code == 400
    assert put(c, {**DATA, "birthday": "2999-01-10"}).status_code == 400
    _, other = member("marti")
    assert put(c, {**DATA, "username": "marti"}).status_code == 409
    assert put(other, DATA, BASE + f"users/{owner.id}").status_code == 405
    assert put(other, {**DATA, "id": str(owner.pk), "role": "ADMIN"}).status_code == 400
    assert DATA.items() <= c.get(ME).json().items()
    assert "phone" not in put(c, {"username": "marina", "display_name": "M"}).json()


def test_photo(client, django_capture_on_commit_callbacks):
    _, c = member("ana")
    result = c.post(ME + "/photo", {"file": picture()})
    photo = result.json()["photo"]
    image = c.get(photo)
    assert image["Content-Type"] == "image/jpeg" and "no-store" in image["Cache-Control"]
    assert Image.open(io.BytesIO(image.content)).size == (512, 512)
    assert client.get(photo).status_code == 401
    for body in [b"invalid", b"0" * (5 * 1024 * 1024 + 1)]:
        assert (
            c.post(ME + "/photo", {"file": SimpleUploadedFile("bad.jpg", body)}).status_code == 400
        )
    assert c.get(photo).status_code == 200
    with django_capture_on_commit_callbacks(execute=True):
        assert c.delete(ME + "/photo").status_code == 204
    assert c.get(photo).status_code == 404
    assert "photo" not in c.get(ME).json()


def test_audience():
    owner, c = member("ana")
    guest, g = member("luis")
    friend, f = member("eva")
    accepted = connect(owner, friend)
    put(c, DATA)
    photo = c.post(ME + "/photo", {"file": picture()}).json()["photo"]
    url = BASE + f"users/{owner.pk}"
    assert set(g.get(url).json()) == {"id", "username", "display_name"}
    assert set(f.get(url).json()) == {"id", "username", "display_name", "photo"}
    assert g.get(photo).status_code == 404
    assert f.get(photo).status_code == 200
    assert c.get(ME + "/audience").json()["items"] == [{"id": str(friend.pk), "username": "eva"}]
    selected = {"visibility": "SELECTED_CONTACTS", "recipients": [str(guest.pk)]}
    assert put(c, selected, ME + "/birthday-access").status_code == 400
    connect(owner, guest)
    assert put(c, selected, ME + "/birthday-access").status_code == 204
    assert c.get(ME).json()["birthday_access"] == selected
    assert g.get(url).json()["birthday"] == DATA["birthday"]
    assert "birthday" not in f.get(url).json()
    accepted.state = "REMOVED"
    accepted.save()
    assert f.get(photo).status_code == 404
    assert (
        put(c, {"visibility": "PRIVATE", "recipients": []}, ME + "/photo-access").status_code == 204
    )
    assert g.get(photo).status_code == 404
    Block.objects.create(blocker=guest, blocked=owner)
    assert g.get(url).status_code == 404
    assert c.get(ME + "/audience").json()["items"] == []


def test_password(django_capture_on_commit_callbacks):
    owner, c = member("ana")
    other = login(owner)
    path = ME + "/password"
    new = "Prueba-de-cambio-9382"
    for old, candidate in [("mal", new), (PWD, PWD), (PWD, "123")]:
        assert (
            c.post(
                path,
                {"current_password": old, "new_password": candidate},
                content_type="application/json",
            ).status_code
            == 400
        )
    assert other.get(ME).status_code == 200
    with django_capture_on_commit_callbacks(execute=True):
        assert (
            c.post(
                path,
                {"current_password": PWD, "new_password": new},
                content_type="application/json",
            ).status_code
            == 204
        )
    assert "contraseña" in mail.outbox[-1].body and new not in mail.outbox[-1].body
    for session in [c, other]:
        assert session.get(ME).status_code == 401
    for password, status in [(PWD, 401), (new, 200)]:
        assert (
            c.post(
                BASE + "auth/login",
                {"email": owner.email, "password": password},
                content_type="application/json",
            ).status_code
            == status
        )


def test_keep_factor():
    owner, c = member("ana")
    Factor.objects.create(account=owner, secret=cipher().encrypt(b"SECRET").decode(), last_step=1)
    LoginSession.objects.update(verified_factor=True)
    Challenge.objects.create(
        account=owner, purpose="login", version=0, expires_at=timezone.now() + timedelta(minutes=3)
    )
    new = "Prueba-de-cambio-9382"
    assert (
        c.post(
            ME + "/password",
            {"current_password": PWD, "new_password": new},
            content_type="application/json",
        ).status_code
        == 204
    )
    assert not Challenge.objects.exists() and not LoginSession.objects.exists()
    assert (
        c.post(
            BASE + "auth/login",
            {"email": owner.email, "password": new},
            content_type="application/json",
        ).json()["state"]
        == "TOTP_REQUIRED"
    )
