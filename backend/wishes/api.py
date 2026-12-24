"""Listas privadas y compartidas. El propietario procede de la sesión."""

from datetime import date

from django.core.validators import URLValidator
from django.db import transaction
from django.http import HttpResponse
from django.utils import timezone

from accounts.models import Policy
from accounts.profiles import access, missing, normalize, require_fields, update_policy, visible
from accounts.security import Problem
from subscriptions.quotas import require_feature
from subscriptions.services import effective_plan, lock_customer

from .models import Image, Wish, Wishlist


def title(data, maximum):
    value = data["title"]
    if not isinstance(value, str) or not 0 < len(value.strip()) <= maximum:
        raise Problem("Revisa el título.")
    return value.strip()


def page(items):
    return {"items": list(items), "next_cursor": None}


def describe(item, user):
    policy = (
        access(item, "list", user)
        if item.account_id == user.pk
        else {"visibility": item.policy.visibility, "recipients": []}
    )
    result = {"id": item.pk, "title": item.title, "owner_id": item.account_id, "access": policy}
    if item.event_date:
        result["event_date"] = item.event_date
    return result


def gift(wish):
    result = {
        "id": wish.pk,
        "title": wish.title,
        "fulfilled": bool(wish.fulfilled_at),
        "images": [i.pk for i in sorted(wish.image_set.all(), key=lambda i: i.position)],
    }
    if wish.link:
        result["link"] = wish.link
    return result


def found(query, pk):
    item = query.filter(pk=pk).first()
    if not item:
        raise missing()
    return item


def read(user, route, sid):
    lists = Wishlist.objects.select_related("account", "policy").order_by("created_at", "pk")
    wishes = Wish.objects.prefetch_related("image_set")
    if route == "me/history":
        require_feature(effective_plan(user), "HISTORY")
        return page(
            gift(w)
            for w in wishes.filter(wishlist__account=user, fulfilled_at__isnull=False).order_by(
                "-fulfilled_at", "pk"
            )
        )
    if route == "lists" or route.startswith("users/"):
        return page(
            describe(i, user)
            for i in lists.filter(account_id=sid or user.pk)
            if visible(i, "list", user)
        )
    if route.startswith("images/"):
        image = found(
            Image.objects.select_related("wish__wishlist__policy", "wish__wishlist__account"), sid
        )
        if not visible(image.wish.wishlist, "list", user):
            raise missing()
        try:
            with image.object_key.open("rb") as file:
                return HttpResponse(
                    file.read(),
                    content_type="image/jpeg",
                    headers={"Cache-Control": "private, no-store"},
                )
        except FileNotFoundError as exc:
            raise missing() from exc
    item = found(lists, sid)
    if not visible(item, "list", user):
        raise missing()
    return page(gift(w) for w in wishes.filter(wishlist=item).order_by("-created_at", "pk"))


def save_list(owner, item, data):
    require_fields(data, ["title", "access"], ["event_date"])
    if not isinstance(data["access"], dict):
        raise Problem("Visibilidad no válida.")
    try:
        event = date.fromisoformat(data["event_date"]) if "event_date" in data else None
        if event and (event.year < 1000 or event.isoformat() != data["event_date"]):
            raise ValueError
    except (TypeError, ValueError) as exc:
        raise Problem("Fecha no válida.") from exc
    if item is None:
        item = Wishlist(account=owner, policy=Policy.objects.create(owner=owner))
    update_policy(owner, item.policy, data["access"])
    item.title = title(data, 150)
    item.event_date = event
    item.save()
    return describe(item, owner)


def save_wish(wish, data):
    require_fields(data, ["title"], ["link"])
    if "link" in data:
        if not isinstance(data["link"], str) or len(data["link"]) > 2048:
            raise Problem("Enlace no válido.")
        URLValidator(schemes=["https"])(data["link"])
    wish.title = title(data, 200)
    wish.link = data.get("link", "")
    wish.save()
    return gift(wish)


def remove(item, images):
    files = [i.object_key for i in images]
    item.delete()
    if isinstance(item, Wishlist):
        item.policy.delete()
    for file in files:
        transaction.on_commit(lambda f=file: f.storage.delete(f.name), robust=True)


@transaction.atomic
def write(request, user, route, data, sid):
    owner = lock_customer(user.pk)
    deleting = request.method == "DELETE"
    if route.startswith("lists"):
        item = found(Wishlist.objects.filter(account=owner), sid) if sid else None
        if deleting:
            return remove(item, Image.objects.filter(wish__wishlist=item))
        if route.endswith("/wishes"):
            return save_wish(Wish(wishlist=item), data)
        return save_list(owner, item, data)
    if route.startswith("images/"):
        image = found(Image.objects.filter(wish__wishlist__account=owner), sid)
        return remove(image, [image])
    wish = found(Wish.objects.filter(wishlist__account=owner), sid)
    if deleting:
        return remove(wish, wish.image_set.all())
    if route.endswith("/fulfillment"):
        require_fields(data, [])
        require_feature(effective_plan(owner), "HISTORY")
        if not wish.fulfilled_at:
            wish.fulfilled_at = timezone.now()
            wish.save(update_fields=["fulfilled_at"])
        return None
    if route.endswith("/images"):
        if len(request.FILES.getlist("file")) != 1:
            raise Problem("Adjunta una imagen.")
        used = set(wish.image_set.values_list("position", flat=True))
        position = next(i for i in range(1, len(used) + 2) if i not in used)
        image = Image.objects.create(
            wish=wish, position=position, object_key=normalize(request.FILES["file"])
        )
        return {"id": image.pk}
    return save_wish(wish, data)


def dispatch(request, user, route, data, sid):
    if user.role != "CLIENT":
        raise Problem("Solo para clientes.", 403, "FORBIDDEN")
    if request.method == "GET":
        return read(user, route, sid)
    return write(request, user, route, data, sid)
