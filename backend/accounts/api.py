import json
import uuid

from django.contrib.auth import logout
from django.contrib.auth.hashers import make_password
from django.contrib.auth.password_validation import validate_password
from django.contrib.auth.validators import UnicodeUsernameValidator
from django.core import signing
from django.core.exceptions import ValidationError
from django.core.validators import validate_email
from django.db import IntegrityError, transaction
from django.http import HttpResponse, JsonResponse
from django.middleware.csrf import get_token
from django.urls import path
from django.utils import timezone
from django.views.decorators.cache import never_cache

from subscriptions import api as billing
from wishes import api as wish_api

from . import administration, contacts, preferences, profiles
from .models import Account, Factor, LoginSession
from .security import Problem, authenticate_session, challenge, current, limit, mail, second_factor


def error(p):
    return JsonResponse(
        {"message": p.message, "code": p.code, "request_id": str(uuid.uuid4())}, status=p.status
    )


def csrf_failure(request, reason=""):
    if request.path.startswith("/api/v1/admin/"):
        administration.denied(request, "admin/csrf")
    return error(Problem("Actualiza la página e inténtalo de nuevo.", 403, "CSRF"))


def text(data, key, maximum=254):
    value = data.get(key)
    if not isinstance(value, str) or not value or len(value) > maximum:
        raise Problem("Revisa los campos del formulario.")
    return value


def register(data, email):
    username = text(data, "username", 50).strip().lstrip("@")
    if not username:
        raise Problem("Indica tu nombre de usuario.")
    UnicodeUsernameValidator()(username)
    password = text(data, "password", 256)
    user = Account(email=email, username=username)
    validate_password(password, user)
    user.set_password(password)
    try:
        with transaction.atomic():
            user.save(force_insert=True)
    except IntegrityError:
        raise Problem(
            "El correo o usuario ya está registrado. Inicia sesión o solicita otro enlace.",
            409,
            "DUPLICATE",
        )
    mail(user, True)


@transaction.atomic
def credentials(request, data, email, route):
    password = text(data, "password", 256)
    user = Account.objects.select_for_update().filter(email=email).first()
    if not user:
        make_password(password)
    if not user or not user.check_password(password) or not user.is_active:
        raise Problem("Correo o contraseña incorrectos.", 401, "CREDENTIALS")
    if not user.verified_at:
        raise Problem("Verifica tu correo antes de entrar.", 403, "UNVERIFIED")
    enabled = Factor.objects.filter(account=user).exists()
    if route != "auth/login":
        if current(request).pk != user.pk or (route == "me/totp/start") == enabled:
            raise Problem("Acción no disponible.", 403)
        step = challenge(request, user, "disable" if enabled else "enroll")
        return {"challenge": step["challenge"]}
    if request.user.is_authenticated:
        raise Problem("Cierra la sesión anterior.", 409)
    if enabled or user.role == "ADMIN":
        return challenge(request, user, "login" if enabled else "enroll")
    return authenticate_session(request, user, False)


def dispatch(request, route, data, sid):
    if route == "auth/csrf":
        return {"csrfToken": get_token(request)}
    if route == "plans":
        return billing.catalog()
    if route in ("auth/register", "auth/login", "auth/resend", "me/totp/start", "me/reauth"):
        email = text(data, "email").lower().strip()
        validate_email(email)
        limit(route, request.META["REMOTE_ADDR"], 40)
        limit(route, email, 3 if route == "auth/resend" else 10)
        if route == "auth/register":
            return register(data, email)
        if route == "auth/resend":
            user = Account.objects.filter(
                email=email, verified_at__isnull=True, is_active=True
            ).first()
            if user:
                mail(user, True)
            return None
        return credentials(request, data, email, route)
    if route == "auth/verify-email":
        try:
            pk, email = signing.loads(text(data, "token", 2048), salt="verify-email", max_age=86400)
        except signing.BadSignature:
            raise Problem("Enlace no válido o caducado. Solicita otro.")
        if not Account.objects.filter(
            pk=pk, email=email, verified_at__isnull=True, is_active=True
        ).update(verified_at=timezone.now()):
            raise Problem("Enlace ya utilizado o no disponible.")
        return None
    if route.startswith("auth/totp/") or route in ("auth/recover", "me/totp/disable"):
        return second_factor(request, data, route.split("/")[-1])
    user = current(request)
    if route == "reports":
        return administration.submit(user, data)
    if route in ("me/preferences", "users/<uuid:sid>/preferences"):
        return preferences.dispatch(request, user, data, sid)
    if route.startswith("contacts") or route in ("me/qr", "blocks"):
        return contacts.dispatch(request, user, route, data, sid)
    if route in ("me/subscription", "me/subscription/cancel", "checkouts"):
        return billing.dispatch(request, user, route, data)
    if route.startswith(("lists", "wishes/", "images/")) or route in (
        "me/history",
        "users/<uuid:sid>/lists",
    ):
        return wish_api.dispatch(request, user, route, data, sid)
    if route.startswith(("me", "users/")):
        return profiles.dispatch(request, user, route, data, sid)
    sessions = LoginSession.objects.filter(
        account=user, version=user.auth_version, expires_at__gt=timezone.now()
    )
    active = request.session["login_id"]
    if route == "auth/logout":
        sessions.filter(pk=active).delete()
        logout(request)
        return None
    if sid:
        if not sessions.filter(pk=sid).delete()[0]:
            raise Problem("Sesión no encontrada.", 404)
        if str(sid) == active:
            logout(request)
        return None
    return {
        "items": [
            {"id": s.pk, "current": str(s.pk) == active, "created_at": s.created_at}
            for s in sessions
        ],
        "next_cursor": None,
    }


@never_cache
def endpoint(request, route, method, sid=None):
    try:
        admin = route.startswith("admin/")
        actor = administration.authorize(request, route) if admin else None
        if request.method not in method.split("|"):
            if admin:
                administration.denied(request, route)
            return error(Problem("Método no permitido.", 405))
        data = {}
        if request.method in ("POST", "PUT", "PATCH") and route not in (
            "me/photo",
            "wishes/<uuid:sid>/images",
        ):
            collection = route == "me/preferences"
            if len(request.body) > (1048576 if collection else 8192):
                raise Problem("Solicitud demasiado grande.")
            if request.body:
                data = json.loads(request.body)
            if not isinstance(data, list if collection else dict):
                raise Problem("Entrada no válida.")
        result = (
            administration.dispatch(request, actor, route, data, sid)
            if admin
            else dispatch(request, route, data, sid)
        )
        if isinstance(result, HttpResponse):
            return result
        if isinstance(result, Problem):
            return error(result)
        if result is None:
            return HttpResponse(status=204)
        created = request.method == "POST" and route in (
            "contacts",
            "reports",
            "checkouts",
            "lists",
            "lists/<uuid:sid>/wishes",
            "wishes/<uuid:sid>/images",
        )
        return JsonResponse(result, status=201 if created else 200)
    except Problem as p:
        return error(p)
    except ValidationError as exc:
        return error(Problem(exc.messages[0]))
    except (json.JSONDecodeError, UnicodeDecodeError):
        return error(Problem("Entrada no válida."))


urlpatterns = [
    path(route, endpoint, {"route": route, "method": method})
    for method, routes in {
        "PATCH": "admin/reports/<uuid:sid> contacts/<uuid:sid>",
        "GET": "admin/stats admin/users admin/users/<uuid:sid>/subscription admin/reports admin/audit users/<uuid:sid>/preferences me/qr me/history users/<uuid:sid>/lists auth/csrf sessions plans me/subscription admin/session users/<uuid:sid> users/<uuid:sid>/photo me/audience",
        "GET|PUT": "me me/preferences",
        "PUT": "wishes/<uuid:sid>/fulfillment me/photo-access me/birthday-access",
        "POST|DELETE": "me/photo",
        "POST": "reports admin/users/<uuid:sid>/suspend admin/users/<uuid:sid>/reactivate contacts/resolve blocks checkouts me/subscription/cancel wishes/<uuid:sid>/images me/password auth/register auth/resend auth/verify-email auth/login auth/logout auth/totp/enroll auth/totp/confirm auth/totp/verify auth/recover me/totp/start me/totp/disable me/reauth",
        "GET|POST": "contacts lists lists/<uuid:sid>/wishes",
        "PUT|DELETE": "lists/<uuid:sid> wishes/<uuid:sid>",
        "GET|DELETE": "images/<uuid:sid>",
        "DELETE": "sessions/<uuid:sid>",
    }.items()
    for route in routes.split()
]
