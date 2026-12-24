"""Altas que ejercitan las cuotas. El propietario procede de la sesión."""

from datetime import date

from django.core.validators import URLValidator
from django.db import transaction

from accounts.models import Policy
from accounts.profiles import missing, normalize, require_fields, update_policy
from accounts.security import Problem
from subscriptions.services import lock_customer

from .models import Image, Wish, Wishlist


def title(data, maximum):
    value = data["title"]
    if not isinstance(value, str) or not 0 < len(value.strip()) <= maximum:
        raise Problem("Revisa el título.")
    return value.strip()


@transaction.atomic
def create(request, user, route, data, sid):
    owner = lock_customer(user.pk)
    if route == "lists":
        require_fields(data, ["title", "access"], ["event_date"])
        if not isinstance(data["access"], dict):
            raise Problem("Visibilidad no válida.")
        try:
            event = date.fromisoformat(data["event_date"]) if "event_date" in data else None
            if event and (event.year < 1000 or event.isoformat() != data["event_date"]):
                raise ValueError
        except (TypeError, ValueError) as exc:
            raise Problem("Fecha no válida.") from exc
        policy = Policy.objects.create(owner=owner)
        update_policy(owner, policy, data["access"])
        item = Wishlist.objects.create(
            account=owner, policy=policy, title=title(data, 150), event_date=event
        )
        result = {
            "id": item.pk,
            "title": item.title,
            "owner_id": owner.pk,
            "access": data["access"],
        }
        if event:
            result["event_date"] = event.isoformat()
        return result
    if route.startswith("lists/"):
        parent = Wishlist.objects.filter(pk=sid, account=owner).first()
        if not parent:
            raise missing()
        require_fields(data, ["title"], ["link"])
        if "link" in data:
            if not isinstance(data["link"], str) or len(data["link"]) > 2048:
                raise Problem("Enlace no válido.")
            URLValidator(schemes=["https"])(data["link"])
        wish = Wish.objects.create(
            wishlist=parent, title=title(data, 200), link=data.get("link", "")
        )
        result = {"id": wish.pk, "title": wish.title, "fulfilled": False, "images": []}
        if wish.link:
            result["link"] = wish.link
        return result
    wish = Wish.objects.filter(pk=sid, wishlist__account=owner).first()
    if not wish:
        raise missing()
    if len(request.FILES.getlist("file")) != 1:
        raise Problem("Adjunta una imagen.")
    used = set(Image.objects.filter(wish=wish).values_list("position", flat=True))
    position = next(i for i in range(1, len(used) + 2) if i not in used)
    image = Image.objects.create(
        wish=wish, position=position, object_key=normalize(request.FILES["file"])
    )
    return {"id": image.pk}
