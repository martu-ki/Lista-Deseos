"""Recursos sujetos a cuotas. La interfaz de listas corresponde a la fase 4."""

from django.db import models, transaction

from accounts.models import Account, Policy, ProfileRecord


class Wishlist(ProfileRecord):
    account = models.ForeignKey(Account, on_delete=models.CASCADE)
    policy = models.OneToOneField(Policy, on_delete=models.PROTECT)
    title = models.CharField(max_length=150)
    event_date = models.DateField(null=True)

    class Meta:
        db_table = "wishlist"

    @transaction.atomic
    def save(self, *args, **kwargs):
        from subscriptions.quotas import check_list

        check_list(self)
        super().save(*args, **kwargs)


class Wish(ProfileRecord):
    wishlist = models.ForeignKey(Wishlist, on_delete=models.CASCADE)
    title = models.CharField(max_length=200)
    link = models.URLField(max_length=2048, blank=True)
    fulfilled_at = models.DateTimeField(null=True)

    class Meta:
        db_table = "wish"

    @transaction.atomic
    def save(self, *args, **kwargs):
        from subscriptions.quotas import check_wish

        check_wish(self)
        super().save(*args, **kwargs)


class Image(ProfileRecord):
    wish = models.ForeignKey(Wish, on_delete=models.CASCADE)
    object_key = models.FileField(upload_to="wishes/")
    position = models.PositiveSmallIntegerField()

    class Meta:
        db_table = "image"
        constraints = (
            models.UniqueConstraint(fields=["wish", "position"], name="wish_image_slot"),
        )

    @transaction.atomic
    def save(self, *args, **kwargs):
        from subscriptions.quotas import check_image

        check_image(self)
        super().save(*args, **kwargs)
