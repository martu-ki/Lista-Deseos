import uuid

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError

from accounts.security import Problem
from subscriptions.models import Checkout
from subscriptions.services import VerifiedPayment, confirm_payment


class Command(BaseCommand):
    help = "Simula la confirmación de un pedido de desarrollo sin realizar un cobro."

    def add_arguments(self, parser):
        parser.add_argument("checkout_id", type=uuid.UUID)

    def handle(self, *args, **options):
        if not settings.DEBUG or not settings.ALLOW_TEST_PAYMENTS:
            raise CommandError("Solo en desarrollo con ALLOW_TEST_PAYMENTS=1.")
        try:
            order = Checkout.objects.get(pk=options["checkout_id"])
            key = str(order.pk)
            result = confirm_payment(
                VerifiedPayment(
                    order.id, order.account_id, order.amount_clp, "CLP", "sandbox", key, key, "PAID"
                )
            )
        except (Checkout.DoesNotExist, Problem) as exc:
            raise CommandError("Pedido de prueba no disponible.") from exc
        self.stdout.write(
            f"Simulación sin cobro. Cobertura hasta {result.covered_until.isoformat()}"
        )
