import uuid

from django.contrib.auth.models import AbstractUser
from django.db import models


class BinaryUUIDField(models.UUIDField):
    """Persist UUIDs in the BINARY(16) format from ADR-006."""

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

    class Meta:
        db_table = "account"
