import uuid

from django.contrib.auth.models import AbstractUser
from django.db import models, transaction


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
    initial_plan = models.CharField(max_length=10, default="FREE", db_column="plan", editable=False)

    @property
    def plan(self):
        from subscriptions.services import effective_plan

        return effective_plan(self).code if self.role == "CLIENT" else None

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


class ProfileRecord(models.Model):
    id = BinaryUUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        abstract = True


class Relation(ProfileRecord):
    low = models.ForeignKey(Account, on_delete=models.CASCADE, related_name="+")
    high = models.ForeignKey(Account, on_delete=models.CASCADE, related_name="+")
    sender = models.ForeignKey(Account, on_delete=models.CASCADE, related_name="+")
    state = models.CharField(max_length=16, default="PENDING")

    class Meta:
        db_table = "relation"
        constraints = (
            models.UniqueConstraint(fields=["low", "high"], name="unique_pair"),
            models.CheckConstraint(
                condition=models.Q(low__lt=models.F("high")), name="ordered_pair"
            ),
            models.CheckConstraint(
                condition=models.Q(sender=models.F("low")) | models.Q(sender=models.F("high")),
                name="sender_in_pair",
            ),
        )

    def other(self, owner):
        return self.high if self.low_id == owner.pk else self.low

    @transaction.atomic
    def save(self, *args, **kwargs):
        from subscriptions.quotas import check_contact

        if self.state == "ACCEPTED":
            check_contact(self)
        super().save(*args, **kwargs)
        if self.state != "ACCEPTED":
            Recipient.objects.filter(relation=self).delete()


class Block(ProfileRecord):
    blocker = models.ForeignKey(Account, on_delete=models.CASCADE, related_name="+")
    blocked = models.ForeignKey(Account, on_delete=models.CASCADE, related_name="+")

    @transaction.atomic
    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        low, high = sorted((self.blocker_id, self.blocked_id))
        pair = Relation.objects.select_for_update().filter(low_id=low, high_id=high).first()
        if pair:
            pair.state = "BLOCKED"
            pair.save(update_fields=["state"])

    class Meta:
        db_table = "block"
        constraints = (
            models.UniqueConstraint(fields=["blocker", "blocked"], name="unique_block"),
            models.CheckConstraint(
                condition=~models.Q(blocker=models.F("blocked")), name="not_self_block"
            ),
        )


class Policy(ProfileRecord):
    owner = models.ForeignKey(Account, on_delete=models.CASCADE)
    visibility = models.CharField(max_length=20, default="PRIVATE")
    relations = models.ManyToManyField(Relation, through="Recipient")

    class Meta:
        db_table = "policy"


class Recipient(ProfileRecord):
    policy = models.ForeignKey(Policy, on_delete=models.CASCADE)
    relation = models.ForeignKey(Relation, on_delete=models.CASCADE)

    class Meta:
        db_table = "recipient"
        constraints = (
            models.UniqueConstraint(fields=["policy", "relation"], name="unique_recipient"),
        )


class Profile(ProfileRecord):
    account = models.OneToOneField(Account, on_delete=models.CASCADE)
    display_name = models.CharField(max_length=80)
    phone = models.CharField(max_length=25, blank=True)
    birthday = models.DateField(null=True, blank=True)
    photo = models.FileField(upload_to="profiles/", blank=True)
    photo_policy = models.OneToOneField(Policy, on_delete=models.PROTECT, related_name="+")
    birthday_policy = models.OneToOneField(Policy, on_delete=models.PROTECT, related_name="+")

    class Meta:
        db_table = "profile"


class Preference(ProfileRecord):
    class Kind(models.TextChoices):
        COLOR = "COLOR", "Color"
        SIZE = "SIZE", "Talla"
        TYPE = "TYPE", "Tipo"
        STYLE = "STYLE", "Estilo"

    account = models.ForeignKey(Account, on_delete=models.CASCADE)
    policy = models.OneToOneField(Policy, on_delete=models.PROTECT)
    kind = models.CharField(max_length=5, choices=Kind.choices)
    value = models.CharField(max_length=200)
    position = models.PositiveIntegerField()

    class Meta:
        db_table = "preference"
        ordering = ("position", "id")
        indexes = (models.Index(fields=["account", "kind"], name="preference_account_kind"),)


class Report(ProfileRecord):
    class Status(models.TextChoices):
        OPEN = "OPEN", "Abierto"
        REVIEWING = "REVIEWING", "En revisión"
        CLOSED = "CLOSED", "Cerrado"

    reporter = models.ForeignKey(Account, on_delete=models.PROTECT, related_name="+")
    subject = models.ForeignKey(Account, on_delete=models.PROTECT, related_name="+")
    reason = models.CharField(max_length=500)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.OPEN)

    class Meta:
        db_table = "report"
        indexes = (models.Index(fields=["status", "created_at", "id"], name="report_status_date"),)


class Audit(ProfileRecord):
    actor = models.ForeignKey(Account, on_delete=models.PROTECT, null=True, related_name="+")
    action = models.CharField(max_length=40)
    target = models.CharField(max_length=150)
    reason = models.CharField(max_length=500, blank=True)
    request_id = BinaryUUIDField(default=uuid.uuid4, editable=False)

    class Meta:
        db_table = "audit"
        indexes = (models.Index(fields=["created_at", "id"], name="audit_date_id"),)
