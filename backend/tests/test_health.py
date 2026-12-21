from unittest.mock import patch

import pytest
from django.core.exceptions import ImproperlyConfigured
from django.db import OperationalError

from config.settings import required


def test_missing_secret(monkeypatch):
    monkeypatch.delenv("DJANGO_SECRET_KEY")
    with pytest.raises(ImproperlyConfigured):
        required("DJANGO_SECRET_KEY")


def test_unavailable(client):
    with patch("config.urls.connection.cursor", side_effect=OperationalError("private")):
        response = client.get("/health/ready")
        assert response.status_code == 503
        assert response.json() == {"status": "unavailable"}
        assert client.get("/health/live").status_code == 200


def test_readiness(client):
    with patch("config.urls.connection.cursor") as cursor:
        assert client.get("/health/ready").json() == {"status": "ready"}
        cursor.return_value.__enter__.return_value.execute.assert_called_once_with("SELECT 1")
    assert client.post("/health/ready").status_code == 405
