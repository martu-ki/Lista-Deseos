from getpass import getpass

from django.contrib.auth.password_validation import validate_password
from django.core.management.base import BaseCommand, CommandError
from django.core.validators import validate_email

from accounts.models import Account
from accounts.security import mail


class Command(BaseCommand):
    help = "Crea una cuenta administrativa pendiente de verificar y activar TOTP."

    def handle(self, *args, **options):
        username = input("Usuario: ").strip()
        email = input("Correo: ").strip().lower()
        validate_email(email)
        user = Account(username=username, email=email, role="ADMIN")
        password = getpass("Contraseña: ")
        if password != getpass("Repetir contraseña: "):
            raise CommandError("Las contraseñas no coinciden.")
        validate_password(password, user)
        user.set_password(password)
        user.full_clean()
        user.save(force_insert=True)
        mail(user, True)
        self.stdout.write("Cuenta creada. Comprueba el correo.")
