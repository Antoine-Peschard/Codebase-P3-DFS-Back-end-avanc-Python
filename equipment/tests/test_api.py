import pytest
from django.urls import reverse
from rest_framework.test import APIClient

from equipment.models import Equipment


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def equipment(db):
    return Equipment.objects.create(name="Ecran 27", category="Ecran")


def test_list_equipment_returns_all_equipment(api_client, equipment):
    url = reverse("equipment-list")

    response = api_client.get(url)

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["name"] == "Ecran 27"


def test_borrow_equipment_returns_200(api_client, equipment):
    url = reverse("equipment-borrow", kwargs={"equipment_id": equipment.id})
    
    response = api_client.put(url, {"first_name": "Ada", "last_name": "Lovelace"}, format="json")
    body = response.json()

    assert response.status_code == 200
    assert body["is_available"] is False
    assert body["borrower_first_name"] == "Ada"
    assert body["borrower_last_name"] == "Lovelace"

    equipment.refresh_from_db()
    assert equipment.is_available is False


def test_borrow_equipment_without_last_name_returns_400(api_client, equipment):
    url = reverse("equipment-borrow", kwargs={"equipment_id": equipment.id})

    response = api_client.put(url, {"first_name": "Ada"}, format="json")
    body = response.json()

    assert response.status_code == 400
    assert "last_name" in body

    equipment.refresh_from_db()
    assert equipment.is_available is True
    assert equipment.borrower_first_name == ""


def test_borrow_an_already_borrowed_equipment_returns_400(api_client, equipment):
    url = reverse("equipment-borrow", kwargs={"equipment_id": equipment.id})
    api_client.put(url, {"first_name": "Ada", "last_name": "Lovelace"}, format="json")

    response = api_client.put(url, {"first_name": "Ape", "last_name": "Dogson"}, format="json")

    assert response.status_code == 400

    equipment.refresh_from_db()
    assert equipment.borrower_first_name == "Ada"
    assert equipment.borrower_last_name == "Lovelace"


def test_borrow_undefined_id_returns_404(api_client, db):
    url = reverse("equipment-borrow", kwargs={"equipment_id": 99999})
    
    response = api_client.put(url, {"first_name": "Ada", "last_name": "Lovelace"}, format="json")

    assert response.status_code == 404


def test_return_a_borrowed_equipment_returns_200(api_client, equipment):
    borrow_url = reverse("equipment-borrow", kwargs={"equipment_id": equipment.id})
    api_client.put(borrow_url, {"first_name": "Ada", "last_name": "Lovelace"}, format="json")

    return_url = reverse("equipment-return", kwargs={"equipment_id": equipment.id})
    response = api_client.put(return_url)
    body = response.json()

    assert response.status_code == 200
    assert body["is_available"] is True

    equipment.refresh_from_db()
    assert equipment.is_available is True
    assert equipment.borrower_first_name == ""
    assert equipment.borrower_last_name == ""


def test_return_an_already_available_equipment_returns_400(api_client, equipment):
    url = reverse("equipment-return", kwargs={"equipment_id": equipment.id})

    response = api_client.put(url)

    assert response.status_code == 400


def test_return_undefined_id_returns_404(api_client, db):
    url = reverse("equipment-return", kwargs={"equipment_id": 99999})
    response = api_client.put(url)

    assert response.status_code == 404   