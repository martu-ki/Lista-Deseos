"""Perfil privado, vistas compartidas y cambios del titular."""

import io
import re
import uuid
from datetime import date

from django.contrib.auth import logout
from django.contrib.auth.password_validation import validate_password
from django.contrib.auth.validators import UnicodeUsernameValidator
from django.core.files.base import ContentFile
from django.db import IntegrityError, transaction
from django.db.models import Q
from django.http import HttpResponse
from django.utils import timezone
from PIL import Image, ImageOps

from .models import Account, Block, Factor, Policy, Profile, Relation
from .security import Problem, limit, mail, revoke

MAX_BYTES = 5 * 1024 * 1024
DEFAULTS = {"photo": "CONTACTS", "birthday": "PRIVATE"}


def missing():
    return Problem("Recurso no disponible.", 404, "NOT_FOUND")


def contacts(owner):
    blocked = Block.objects.filter(blocker=owner).values("blocked")
    blockers = Block.objects.filter(blocked=owner).values("blocker")
    pairs = Relation.objects.filter(
        Q(low=owner) | Q(high=owner),
        state="ACCEPTED",
        high__is_active=True,
        low__is_active=True,
        high__verified_at__isnull=False,
        low__verified_at__isnull=False,
        high__role="CLIENT",
        low__role="CLIENT",
    )
    for ids in (blocked, blockers):
        pairs = pairs.exclude(Q(low__in=ids) | Q(high__in=ids))
    return pairs.select_related("low", "high")


def access(profile, field, owner):
    if not profile:
        return {"visibility": DEFAULTS[field], "recipients": []}
    policy = profile.policy if field == "list" else getattr(profile, field + "_policy")
    ids = []
    if policy.visibility == "SELECTED_CONTACTS":
        ids = [str(r.other(owner).pk) for r in contacts(owner).filter(policy=policy)]
        if not ids:
            return {"visibility": "PRIVATE", "recipients": []}
    return {"visibility": policy.visibility, "recipients": ids}


def visible(profile, field, viewer):
    if viewer.pk == profile.account_id:
        return True
    policy = profile.policy if field == "list" else getattr(profile, field + "_policy")
    if policy.owner_id != profile.account_id or policy.visibility == "PRIVATE":
        return False
    pair = contacts(profile.account).filter(Q(low=viewer) | Q(high=viewer))
    if policy.visibility == "SELECTED_CONTACTS":
        return pair.filter(policy=policy).exists()
    return policy.visibility == "CONTACTS" and pair.exists()


def read(owner, viewer, photo_only=False):
    profile = (
        Profile.objects.select_related("photo_policy", "birthday_policy", "account")
        .filter(account=owner)
        .first()
    )
    result = {
        "id": owner.pk,
        "username": owner.username,
        "display_name": profile.display_name if profile else owner.username,
    }
    if profile and profile.photo and visible(profile, "photo", viewer):
        if photo_only:
            try:
                with profile.photo.open("rb") as f:
                    return HttpResponse(f.read(), content_type="image/jpeg")
            except FileNotFoundError:
                raise missing() from None
        result["photo"] = f"/api/v1/users/{owner.pk}/photo"
    if photo_only:
        raise missing()
    if profile and profile.birthday and visible(profile, "birthday", viewer):
        result["birthday"] = profile.birthday.isoformat()
    if viewer.pk == owner.pk:
        result.update(
            email=owner.email,
            role=owner.role,
            totp_enabled=Factor.objects.filter(account=owner).exists(),
        )
        if profile and profile.phone:
            result["phone"] = profile.phone
        for field in DEFAULTS:
            result[field + "_access"] = access(profile, field, owner)
    return result


def normalize(upload):
    if not upload or upload.size > MAX_BYTES:
        raise Problem("Selecciona una foto de hasta 5 MB.")
    try:
        with Image.open(upload, formats=["JPEG", "PNG", "WEBP"]) as image:
            if image.width * image.height > 16_000_000 or getattr(image, "is_animated", False):
                raise Problem("Usa una imagen fija de hasta 16 megapíxeles.")
            image.thumbnail((1024, 1024))
            rgba = ImageOps.exif_transpose(image).convert("RGBA")
            background = Image.new("RGB", rgba.size, "white")
            background.paste(rgba, mask=rgba.getchannel("A"))
            output = io.BytesIO()
            ImageOps.fit(background, (512, 512), method=Image.Resampling.LANCZOS).save(
                output, "JPEG", quality=88
            )
    except (Image.DecompressionBombError, OSError, ValueError, SyntaxError) as exc:
        raise Problem("Usa una imagen JPEG, PNG o WebP válida.") from exc
    return ContentFile(output.getvalue(), name=f"{uuid.uuid4().hex}.jpg")


def require_fields(data, required, optional=()):
    if not set(required) <= data.keys() or data.keys() - set(required) - set(optional):
        raise Problem("Revisa los campos enviados.")


def edit(owner, profile, data):
    require_fields(data, ["username", "display_name"], ["phone", "birthday"])
    if not all(isinstance(v, str) for v in data.values()):
        raise Problem("Datos no válidos.")
    username = data["username"].strip().removeprefix("@")
    name = data["display_name"].strip()
    if not username or len(username) > 50 or not name or len(name) > 80:
        raise Problem("Revisa el nombre público y el nombre de usuario.")
    UnicodeUsernameValidator()(username)
    phone = data.get("phone", "").strip()
    if phone and (
        not re.fullmatch(r"\+?[0-9 ()-]{7,24}", phone)
        or not 7 <= sum(c.isdigit() for c in phone) <= 15
    ):
        raise Problem("Indica un teléfono válido con 7 a 15 dígitos.")
    birthday = None
    if data.get("birthday"):
        try:
            birthday = date.fromisoformat(data["birthday"])
        except ValueError as exc:
            raise Problem("Fecha de nacimiento no válida.") from exc
        if (
            birthday > timezone.localdate()
            or birthday.year < 1000
            or birthday.isoformat() != data["birthday"]
        ):
            raise Problem("Revisa la fecha de nacimiento. No puede ser futura.")
    owner.username = username
    try:
        owner.save(update_fields=["username"])
    except IntegrityError as exc:
        raise Problem("Ese nombre de usuario ya está ocupado.", 409, "DUPLICATE") from exc
    profile.display_name = name
    profile.phone = phone
    profile.birthday = birthday
    profile.save()


def validate_access(owner, data, eligible=None):
    if not isinstance(data, dict):
        raise Problem("Revisa los permisos.")

    require_fields(data, ["visibility", "recipients"])
    mode = data["visibility"]
    ids = data["recipients"]
    if (
        mode not in ("PRIVATE", "CONTACTS", "SELECTED_CONTACTS")
        or not isinstance(ids, list)
        or bool(ids) != (mode == "SELECTED_CONTACTS")
    ):
        raise Problem("Revisa la visibilidad y los contactos seleccionados.")
    if eligible is None:
        eligible = {str(r.other(owner).pk): r for r in contacts(owner)} if ids else {}
    if not all(isinstance(i, str) and i in eligible for i in ids) or len(set(ids)) != len(ids):
        raise Problem("Solo puedes elegir contactos aceptados sin repetir.")
    return mode, [eligible[i] for i in ids]


def update_policy(owner, policy, data):
    policy.visibility, relations = validate_access(owner, data)
    policy.save(update_fields=["visibility"])
    policy.relations.set(relations)


def password(request, owner, data):
    require_fields(data, ["current_password", "new_password"])
    limit("password", str(owner.pk), 5)
    old, new = data["current_password"], data["new_password"]
    if not all(
        isinstance(p, str) and 0 < len(p) <= 256 for p in [old, new]
    ) or not owner.check_password(old):
        raise Problem("La contraseña actual no es correcta.")
    if old == new:
        raise Problem("La nueva contraseña debe ser diferente.")
    validate_password(new, owner)
    owner.set_password(new)
    owner.save(update_fields=["password"])
    revoke(owner)
    logout(request)
    transaction.on_commit(lambda: mail(owner, password_changed=True))


@transaction.atomic
def write(request, user, route, data, upload):
    owner = Account.objects.select_for_update().get(pk=user.pk)
    if owner.auth_version != user.auth_version or not owner.is_active:
        raise Problem("Vuelve a iniciar sesión.", 401, "UNAUTHENTICATED")
    if route == "me/password":
        return password(request, owner, data)
    profile = Profile.objects.filter(account=owner).first()
    if not profile:
        profile = Profile.objects.create(
            account=owner,
            display_name=owner.username,
            photo_policy=Policy.objects.create(owner=owner, visibility="CONTACTS"),
            birthday_policy=Policy.objects.create(owner=owner),
        )
    if route == "me":
        edit(owner, profile, data)
        return read(owner, owner)
    if route == "me/photo":
        previous = profile.photo.name
        storage = profile.photo.storage
        profile.photo = upload or ""
        profile.save(update_fields=["photo"])
        if previous:
            transaction.on_commit(lambda: storage.delete(previous), robust=True)
        return read(owner, owner) if upload else None
    policy = profile.photo_policy if route == "me/photo-access" else profile.birthday_policy
    update_policy(owner, policy, data)
    return None


def dispatch(request, user, route, data, sid):
    if user.role != "CLIENT" and route in (
        "users/<uuid:sid>",
        "me/audience",
        "me/photo-access",
        "me/birthday-access",
    ):
        raise Problem("Acceso denegado.", 403, "FORBIDDEN")
    if route == "me" and request.method == "GET":
        return read(user, user)
    if route.startswith("users/"):
        if sid == user.pk:
            if route.endswith("/photo"):
                return read(user, user, True)
            return {
                k: v
                for k, v in read(user, user).items()
                if k in ("id", "username", "display_name", "photo", "birthday")
            }
        owner = Account.objects.filter(
            pk=sid, is_active=True, role="CLIENT", verified_at__isnull=False
        ).first()
        if (
            not owner
            or user.role != "CLIENT"
            or Block.objects.filter(
                Q(blocker=user, blocked=owner) | Q(blocker=owner, blocked=user)
            ).exists()
        ):
            raise missing()
        return read(owner, user, route.endswith("/photo"))
    if route == "me/audience":
        return {
            "items": [
                {"id": r.other(user).pk, "username": r.other(user).username} for r in contacts(user)
            ]
        }
    upload = None
    if route == "me/photo" and request.method == "POST":
        if len(request.FILES.getlist("file")) != 1:
            raise Problem("Selecciona una sola fotografía.")
        upload = normalize(request.FILES["file"])
    return write(request, user, route, data, upload)
