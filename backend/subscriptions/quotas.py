"""Comprobar y guardar en la misma transacción, después de bloquear al titular."""

from django.db.models import Count, Max, Q

from accounts.models import Block, Relation
from accounts.security import Problem
from wishes.models import Image, Wish, Wishlist

from .services import effective_plan, lock_customer


def enforce(limit, used, code, label):
    if limit is not None and used >= limit:
        raise Problem(
            f"Límite de {label} alcanzado ({limit}). Elimina un elemento para añadir otro o revisa tu plan.",
            409,
            code,
        )


def require_feature(plan, feature):
    if feature not in plan.features:
        raise Problem("Esta función requiere PREMIUM.", 403, "PREMIUM_REQUIRED")


def contact_count(user):
    return Relation.objects.filter(Q(low=user) | Q(high=user), state="ACCEPTED").count()


def check_contact(pair):
    if pair.low_id >= pair.high_id:
        raise Problem("La relación no es válida.")
    owners = [lock_customer(pk) for pk in (pair.low_id, pair.high_id)]
    previous = Relation.objects.filter(pk=pair.pk).first()
    if previous and (previous.low_id, previous.high_id) != (pair.low_id, pair.high_id):
        raise Problem("No se puede transferir una relación.")
    if Block.objects.filter(
        Q(blocker=owners[0], blocked=owners[1]) | Q(blocker=owners[1], blocked=owners[0])
    ).exists():
        raise Problem("La relación está bloqueada.", 403, "BLOCKED")
    if previous and previous.state == "ACCEPTED":
        return
    for owner in owners:
        enforce(
            effective_plan(owner).contact_limit,
            contact_count(owner),
            "CONTACT_LIMIT_REACHED",
            "contactos",
        )


def check_list(item):
    owner = lock_customer(item.account_id)
    plan = effective_plan(owner)
    previous = Wishlist.objects.filter(pk=item.pk).first()
    if previous and previous.account_id != owner.pk:
        raise Problem("No se puede transferir una lista.")
    if item.event_date and (not previous or previous.event_date != item.event_date):
        require_feature(plan, "EVENTS")
    if not previous:
        enforce(
            plan.list_limit,
            Wishlist.objects.filter(account=owner).count(),
            "LIST_LIMIT_REACHED",
            "listas",
        )


def check_wish(item):
    owner = lock_customer(item.wishlist.account_id)
    if not Wish.objects.filter(pk=item.pk, wishlist_id=item.wishlist_id).exists():
        enforce(
            effective_plan(owner).wish_limit,
            Wish.objects.filter(wishlist_id=item.wishlist_id).count(),
            "WISH_LIMIT_REACHED",
            "deseos por lista",
        )


def check_image(item):
    owner = lock_customer(item.wish.wishlist.account_id)
    if not Image.objects.filter(pk=item.pk, wish_id=item.wish_id).exists():
        enforce(
            effective_plan(owner).image_limit,
            Image.objects.filter(wish_id=item.wish_id).count(),
            "IMAGE_LIMIT_REACHED",
            "imágenes por deseo",
        )


def peak(query, field):
    return query.annotate(amount=Count(field)).aggregate(highest=Max("amount"))["highest"] or 0


def usage(user):
    lists = Wishlist.objects.filter(account=user)
    return {
        "lists": lists.count(),
        "contacts": contact_count(user),
        "wishes_per_list": peak(lists, "wish"),
        "images_per_wish": peak(Wish.objects.filter(wishlist__account=user), "image"),
    }
