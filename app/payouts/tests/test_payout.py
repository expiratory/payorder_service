from typing import Any
from unittest.mock import patch

import pytest
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient

from payouts.models import Payout


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def payout_data():
    return {
        "amount": "100.00",
        "currency": "USD",
        "recipient_details": {"account": "1234567890"},
        "description": "Test payout",
    }


@pytest.mark.django_db
class TestPayoutViewSet:
    @pytest.mark.django_db(transaction=True)
    def test_create_payout(self, api_client: APIClient, payout_data: dict[str, Any]):
        url = reverse("payout-list")
        with patch("payouts.tasks.create_payout.delay") as mock_task:
            response = api_client.post(url, payout_data, format="json")

        assert response.status_code == status.HTTP_201_CREATED
        assert response.data["amount"] == "100.0000"
        assert response.data["currency"] == "USD"
        assert response.data["status"] == Payout.Status.PENDING
        assert response.data["recipient_details"] == {"account": "1234567890"}
        assert response.data["description"] == "Test payout"
        assert response.data["created_at"] is not None
        assert response.data["updated_at"] is not None

        mock_task.assert_called_once()
        assert mock_task.call_args[1]["payout_id"] == response.data["id"]

    def test_list_payouts(self, api_client, payout_data):
        payout = Payout.objects.create(**payout_data)

        url = reverse("payout-list")
        response = api_client.get(url)

        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 1
        assert response.data[0]["id"] == payout.id
        assert response.data[0]["amount"] == "100.0000"
        assert response.data[0]["currency"] == "USD"
        assert response.data[0]["recipient_details"] == {"account": "1234567890"}
        assert response.data[0]["description"] == "Test payout"
        assert response.data[0]["created_at"] is not None
        assert response.data[0]["updated_at"] is not None

    def test_retrieve_payout(self, api_client, payout_data):
        payout = Payout.objects.create(**payout_data)

        url = reverse("payout-detail", args=[payout.id])
        response = api_client.get(url)

        assert response.status_code == status.HTTP_200_OK
        assert response.data["id"] == payout.id
        assert response.data["amount"] == "100.0000"
        assert response.data["currency"] == "USD"
        assert response.data["recipient_details"] == {"account": "1234567890"}
        assert response.data["description"] == "Test payout"
        assert response.data["created_at"] is not None
        assert response.data["updated_at"] is not None

    def test_update_payout_status(self, api_client, payout_data):
        payout = Payout.objects.create(**payout_data)
        old_status = payout.status
        assert old_status == Payout.Status.PENDING

        url = reverse("payout-detail", args=[payout.id])
        new_status = Payout.Status.PROCESSING
        response = api_client.patch(url, {"status": new_status}, format="json")

        assert response.status_code == status.HTTP_200_OK
        assert response.data["status"] == new_status

        payout.refresh_from_db()
        assert payout.status == new_status

    def test_delete_payout(self, api_client, payout_data):
        payout = Payout.objects.create(**payout_data)

        url = reverse("payout-detail", args=[payout.id])
        response = api_client.delete(url)

        assert response.status_code == status.HTTP_204_NO_CONTENT
        assert not Payout.objects.filter(id=payout.id).exists()

    def test_create_payout_validation(self, api_client):
        url = reverse("payout-list")
        invalid_data = {
            "amount": "-100.00",
            "currency": "INVALID",
        }
        response = api_client.post(url, invalid_data, format="json")

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert "amount" in response.data
        assert "currency" in response.data
        assert "recipient_details" in response.data

    def test_update_payout_validation(self, api_client, payout_data):
        payout = Payout.objects.create(**payout_data)
        old_status = payout.status
        assert old_status == Payout.Status.PENDING

        url = reverse("payout-detail", args=[payout.id])
        new_status = "INVALID"
        response = api_client.patch(url, {"status": new_status}, format="json")

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert "status" in response.data

        payout.refresh_from_db()
        assert payout.status == old_status
