import uuid

from django.contrib.auth.models import AbstractUser
from django.db import models


class BinaryUUIDField(models.UUIDField):
    """Persist UUIDs in the BINARY(16) format from ADR-006."""

    def get_internal_type(self):
        # Avoid the MySQL UUIDField converter, which expects hexadecimal text.
        return "BinaryUUIDField"

    def db_type(self, connection):
        return "binary(16)"

    def get_db_prep_value(self, value, connection, prepared=False):
        return None if value is None else self.to_python(value).bytes

    def from_db_value(self, value, expression, connection):
        return None if value is None else uuid.UUID(bytes=bytes(value))


class Account(AbstractUser):
    id = BinaryUUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    email = models.EmailField(unique=True)
    username = models.CharField(max_length=50, unique=True)
    password = models.CharField(max_length=255, db_column="password_hash")
    date_joined = models.DateTimeField(auto_now_add=True, db_column="created_at")
    verified_at = models.DateTimeField(null=True)
    role = models.CharField(
        max_length=10, default="CLIENT", choices=[("CLIENT", "Cliente"), ("ADMIN", "Administrador")]
    )
    plan = models.CharField(max_length=10, default="FREE")
    auth_version = models.PositiveIntegerField(default=0)

    class Meta:
        db_table = "account"


class Factor(models.Model):
    account = models.OneToOneField(Account, on_delete=models.CASCADE)
    secret = models.TextField()
    last_step = models.BigIntegerField()


class RecoveryCode(models.Model):
    account = models.ForeignKey(Account, on_delete=models.CASCADE)
    digest = models.CharField(max_length=64)


class Challenge(models.Model):
    id = BinaryUUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    account = models.ForeignKey(Account, on_delete=models.CASCADE)
    purpose = models.CharField(max_length=16)
    expires_at = models.DateTimeField()
    version = models.PositiveIntegerField()
    secret = models.TextField(blank=True)
    attempts = models.PositiveSmallIntegerField(default=0)


class LoginSession(models.Model):
    id = BinaryUUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    account = models.ForeignKey(Account, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()
    verified_factor = models.BooleanField()
    version = models.PositiveIntegerField()
