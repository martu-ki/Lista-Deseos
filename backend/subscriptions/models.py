from django.db import models
from django.db.models.signals import post_save
from django.dispatch import receiver

from accounts.models import Account, ProfileRecord


class Plan(ProfileRecord):
    code = models.CharField(max_length=10, unique=True)
    monthly_clp = models.PositiveIntegerField()
    annual_clp = models.PositiveIntegerField()
    list_limit = models.PositiveIntegerField(null=True)
    wish_limit = models.PositiveIntegerField(null=True)
    contact_limit = models.PositiveIntegerField(null=True)
    image_limit = models.PositiveIntegerField()
    features = models.JSONField()

    class Meta:
        db_table = "plan"


class Subscription(ProfileRecord):
    class State(models.TextChoices):
        FREE = "FREE"
        PENDING_PAYMENT = "PENDING_PAYMENT"
        ACTIVE = "ACTIVE"
        PAST_DUE = "PAST_DUE"
        CANCELLED = "CANCELLED"
        EXPIRED = "EXPIRED"

    account = models.OneToOneField(Account, on_delete=models.CASCADE)
    plan = models.ForeignKey(Plan, on_delete=models.PROTECT)
    state = models.CharField(max_length=20, choices=State.choices, default=State.FREE)
    covered_until = models.DateTimeField(null=True)
    interval = models.CharField(max_length=5, blank=True)

    class Meta:
        db_table = "subscription"


@receiver(post_save, sender=Account)
def start_free(sender, instance, created, raw, **kwargs):
    if created and not raw and instance.role == "CLIENT":
        Subscription.objects.create(account=instance, plan=Plan.objects.get(code="FREE"))


class Checkout(ProfileRecord):
    account = models.ForeignKey(Account, on_delete=models.PROTECT)
    idem_key = models.CharField(max_length=100)
    interval_code = models.CharField(max_length=5)
    amount_clp = models.PositiveIntegerField()
    settled_at = models.DateTimeField(null=True)
    cancelled_at = models.DateTimeField(null=True)

    class Meta:
        db_table = "checkout"
        constraints = (
            models.UniqueConstraint(fields=["account", "idem_key"], name="checkout_idempotency"),
        )


class PaymentEvent(ProfileRecord):
    checkout = models.OneToOneField(Checkout, on_delete=models.PROTECT)
    provider = models.CharField(max_length=32)
    event_ref = models.CharField(max_length=100)
    payment_ref = models.CharField(max_length=100)
    processed_at = models.DateTimeField()

    class Meta:
        db_table = "payment_event"
        constraints = (
            models.UniqueConstraint(fields=["provider", "event_ref"], name="provider_event"),
            models.UniqueConstraint(fields=["provider", "payment_ref"], name="provider_payment"),
        )
