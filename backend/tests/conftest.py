"""Las pruebas transaccionales vacían el catálogo al finalizar cada caso."""

from importlib import import_module

import pytest
from django.apps import apps


@pytest.fixture(autouse=True)
def restore_catalog_for_transactions(request):
    marker = request.node.get_closest_marker("django_db")
    if marker and marker.kwargs.get("transaction"):
        request.getfixturevalue("transactional_db")
        import_module("subscriptions.migrations.0002_catalog").seed(apps, None)
