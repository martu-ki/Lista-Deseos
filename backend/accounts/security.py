import base64
import hashlib
import hmac
import logging
import secrets
import time
from datetime import timedelta

import pyotp
from cryptography.fernet import Fernet
from django.conf import settings
from django.contrib.auth import login, logout
from django.core import signing
from django.core.cache import cache
from django.core.mail import send_mail
from django.db import transaction
from django.utils import timezone
from django.utils.crypto import salted_hmac

from .models import Challenge, Factor, LoginSession, RecoveryCode

log = logging.getLogger(__name__)


class Problem(Exception):
    def __init__(self, message, status=400, code="INVALID"):
        self.message, self.status, self.code = message, status, code


def limit(scope, identity, count=10):
    key = "auth:" + hashlib.sha256(f"{scope}:{identity}".encode()).hexdigest()
    cache.add(key, 0, 300)
    if cache.incr(key) > count:
        raise Problem("Demasiados intentos. Vuelve en 5 minutos.", 429, "THROTTLED")


def mail(account, verification=False, password_changed=False):
    body = "Cambió la configuración de doble factor de tu cuenta. Si no fuiste tú, contacta con soporte."
    if password_changed:
        body = "Se cambió tu contraseña y se cerraron todas las sesiones. Si no fuiste tú, contacta con soporte."
    if verification:
        token = signing.dumps([str(account.pk), account.email], salt="verify-email")
        body = f"Para verificar tu correo, abre este enlace en las próximas 24 horas:\n\n{settings.PUBLIC_ORIGIN}/#verify={token}\n\nSi no solicitaste esta cuenta, ignora este mensaje."
    try:
        send_mail(
            "Verifica tu correo" if verification else "Cambio de seguridad",
            body,
            None,
            [account.email],
        )
    except (OSError, ValueError):
        log.error("No se pudo entregar el correo de cuenta")
        if verification:
            raise Problem(
                "No se pudo enviar el correo. Solicita un nuevo enlace.", 503, "MAIL_ERROR"
            )


def digest(code):
    return salted_hmac("recovery", code, algorithm="sha256").hexdigest()


def cipher():
    return Fernet(
        base64.urlsafe_b64encode(
            salted_hmac("factor-encryption", "v1", algorithm="sha256").digest()
        )
    )


def challenge(request, account, purpose):
    old = request.session.pop("pending", None)
    if old:
        Challenge.objects.filter(pk=old).delete()
    item = Challenge.objects.create(
        account=account,
        version=account.auth_version,
        purpose=purpose,
        expires_at=timezone.now() + timedelta(minutes=5),
    )
    request.session["pending"] = str(item.id)
    return {
        "state": "TOTP_REQUIRED" if purpose == "login" else "ENROLL_REQUIRED",
        "challenge": str(item.id),
        "expires_at": item.expires_at.isoformat(),
    }


def authenticate_session(request, account, verified):
    login(request, account)
    entry = LoginSession.objects.create(
        account=account,
        version=account.auth_version,
        verified_factor=verified,
        expires_at=request.session.get_expiry_date(),
    )
    request.session["login_id"] = str(entry.pk)
    return {"state": "AUTHENTICATED"}


def current(request):
    user = request.user
    if not user.is_authenticated or not user.verified_at or not user.is_active:
        raise Problem("Inicia sesión.", 401, "UNAUTHENTICATED")
    session = LoginSession.objects.filter(
        pk=request.session.get("login_id"),
        account=user,
        version=user.auth_version,
        expires_at__gt=timezone.now(),
    ).first()
    if not session or (
        (user.role == "ADMIN" or Factor.objects.filter(account=user).exists())
        and not session.verified_factor
    ):
        logout(request)
        raise Problem("Vuelve a iniciar sesión.", 401, "UNAUTHENTICATED")
    return user


def revoke(account):
    account.auth_version += 1
    account.save(update_fields=["auth_version"])
    LoginSession.objects.filter(account=account).delete()
    Challenge.objects.filter(account=account).delete()


def verify_step(secret, code, previous=-1):
    if not code.isascii():
        return None
    totp = pyotp.TOTP(secret)
    step = int(time.time()) // 30
    for candidate in (step, step - 1, step + 1):
        if candidate > previous and hmac.compare_digest(totp.at(candidate * 30), code):
            return candidate
    return None


@transaction.atomic
def second_factor(request, data, action):
    from .models import Account

    pending = request.session.get("pending")
    expired = Problem("El desafío caducó. Vuelve a iniciar el proceso.", 400, "EXPIRED")
    if not pending or pending != data.get("challenge"):
        raise expired
    account_id = Challenge.objects.filter(pk=pending).values_list("account_id", flat=True).first()
    account = (
        Account.objects.select_for_update()
        .filter(pk=account_id, is_active=True, verified_at__isnull=False)
        .first()
    )
    if not account:
        raise expired
    item = (
        Challenge.objects.select_for_update()
        .filter(
            pk=pending, version=account.auth_version, expires_at__gt=timezone.now(), attempts__lt=5
        )
        .first()
    )
    expected = {
        "enroll": "enroll",
        "confirm": "enroll",
        "recover": "login",
        "verify": "login",
        "disable": "disable",
    }
    if (
        not item
        or item.purpose != expected[action]
        or (request.user.is_authenticated and request.user.pk != account.pk)
    ):
        raise expired
    if action == "enroll":
        if not item.secret:
            item.secret = cipher().encrypt(pyotp.random_base32().encode()).decode()
            item.save(update_fields=["secret"])
        secret = cipher().decrypt(item.secret).decode()
        return {
            "secret": secret,
            "provisioning_uri": pyotp.TOTP(secret).provisioning_uri(
                account.email, issuer_name="Lista de Deseos"
            ),
        }
    code = data.get("code")
    if not isinstance(code, str) or len(code) > 100:
        raise Problem("Código no válido.")
    factor = Factor.objects.filter(account=account).first()
    if action == "recover":
        deleted, _ = RecoveryCode.objects.filter(account=account, digest=digest(code)).delete()
        if deleted:
            revoke(account)
            transaction.on_commit(lambda: mail(account))
            return challenge(request, account, "enroll")
    else:
        source = item if action == "confirm" else factor
        if not source or not source.secret:
            raise expired
        step = verify_step(
            cipher().decrypt(source.secret).decode(), code, getattr(source, "last_step", -1)
        )
        if step is not None:
            item.delete()
            request.session.pop("pending", None)
            if action == "verify":
                factor.last_step = step
                factor.save(update_fields=["last_step"])
                return authenticate_session(request, account, True)
            if action == "disable" and (
                account.role != "CLIENT" or current(request).pk != account.pk
            ):
                raise Problem("Acceso denegado.", 403)
            revoke(account)
            RecoveryCode.objects.filter(account=account).delete()
            logout(request)
            transaction.on_commit(lambda: mail(account))
            if action == "disable":
                factor.delete()
                return None
            Factor.objects.update_or_create(
                account=account, defaults={"secret": item.secret, "last_step": step}
            )
            codes = [secrets.token_hex(10) for _ in range(10)]
            RecoveryCode.objects.bulk_create(
                [RecoveryCode(account=account, digest=digest(c)) for c in codes]
            )
            return {"codes": codes}
    item.attempts += 1
    item.save(update_fields=["attempts"])
    log.warning("Segundo factor rechazado para cuenta %s", account.pk)
    # Retornar el fallo permite confirmar el contador en la transacción.
    return Problem("Código incorrecto o ya utilizado.", 400, "INVALID_CODE")
