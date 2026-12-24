from io import BytesIO

import pytest
from PIL import Image as Picture
from test_subscriptions import ACCESS, BASE, activate, browser, customer

from accounts.models import Block, Relation
from wishes.models import Image

pytestmark = pytest.mark.django_db


def test_lists_and_files(settings, tmp_path, django_capture_on_commit_callbacks):
    settings.MEDIA_ROOT = tmp_path
    owner, other = customer(), customer("lucia")
    c, d = browser(owner), browser(other)
    lists = BASE + "lists"
    data = {"title": "Regalos", "access": ACCESS}
    lid = c.post(lists, data, content_type="application/json").json()["id"]
    path = lists + "/" + lid
    wishes = path + "/wishes"
    gift = {"title": "Auriculares", "link": "https://example.org/audio"}
    w = c.post(wishes, gift, content_type="application/json")
    assert w.status_code == 201
    item = BASE + "wishes/" + w.json()["id"]
    assert c.get(wishes).json()["items"][0]["link"] == gift["link"]
    assert c.get(lists).status_code == 200
    assert d.get(wishes).status_code == 404
    assert d.delete(path).status_code == 404
    assert d.put(item, gift, content_type="application/json").status_code == 404
    assert (
        c.put(item, dict(gift, link="javascript:bad"), content_type="application/json").status_code
        == 400
    )
    assert (
        c.put(item, {"title": "Nuevos"}, content_type="application/json").json()["title"]
        == "Nuevos"
    )
    f = BytesIO()
    Picture.new("RGB", (10, 10)).save(f, "PNG")
    f.name = "foto.png"
    f.seek(0)
    photo = BASE + "images/" + c.post(item + "/images", {"file": f}).json()["id"]
    assert c.get(wishes).json()["items"][0]["images"] == [photo.split("/")[-1]]
    file = Image.objects.get().object_key
    assert d.get(photo).status_code == 404
    lo, hi = sorted([owner, other], key=lambda a: a.pk)
    Relation.objects.create(low=lo, high=hi, sender=owner, state="ACCEPTED")
    data["access"] = {"visibility": "SELECTED_CONTACTS", "recipients": [str(other.pk)]}
    assert c.put(path, data, content_type="application/json").status_code == 200
    shared = BASE + f"users/{owner.pk}/lists"
    assert d.get(shared).json()["items"][0]["access"]["recipients"] == []
    assert d.get(wishes).status_code == 200
    assert d.get(photo)["Cache-Control"].startswith("private")
    assert d.delete(photo).status_code == 404
    Block.objects.create(blocker=other, blocked=owner)
    assert d.get(photo).status_code == 404
    assert d.get(wishes).status_code == 404
    with django_capture_on_commit_callbacks(execute=True):
        assert c.delete(path).status_code == 204
    assert not file.storage.exists(file.name)
    assert c.get(lists).json()["items"] == []


def test_history_and_events():
    u = customer()
    c = browser(u)
    event = {"title": "Boda", "access": ACCESS, "event_date": "2030-04-05"}
    url = BASE + "lists"
    history = BASE + "me/history"
    assert c.get(history).status_code == 403
    assert c.post(url, event, content_type="application/json").status_code == 403
    activate(u)
    lid = c.post(url, event, content_type="application/json").json()["id"]
    wishes = url + "/" + lid + "/wishes"
    wid = c.post(wishes, {"title": "Libro"}, content_type="application/json").json()["id"]
    item = BASE + "wishes/" + wid
    for _ in range(2):
        assert c.put(item + "/fulfillment").status_code == 204
    assert [w["id"] for w in c.get(history).json()["items"]] == [wid]
    assert c.delete(item).status_code == 204
    assert not c.get(history).json()["items"]
