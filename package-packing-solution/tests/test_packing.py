import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.models import Package
from app.packing import calculate_packing

client = TestClient(app)

def pkg(id, w=10, h=10, l=10, weight=5):
    return Package(id=id, width=w, height=h, length=l, weight=weight)

def test_empty_input_returns_zero():
    assert calculate_packing([])["boxes_required"] == 0

def test_one_package_uses_one_box():
    result = calculate_packing([pkg(1)])
    assert result["boxes_required"] == 1
    assert result["box_assignments"][0]["package_ids"] == [1]

def test_multiple_small_packages_can_share_box():
    result = calculate_packing([pkg(1), pkg(2), pkg(3)])
    assert result["boxes_required"] == 1

def test_weight_capacity_forces_another_box():
    result = calculate_packing([pkg(1, weight=600), pkg(2, weight=600)])
    assert result["boxes_required"] == 2

def test_oversized_package_is_rejected():
    with pytest.raises(ValueError, match="cannot fit"):
        calculate_packing([pkg(1, w=500, h=500, l=500)])

def test_api_returns_count():
    response = client.post("/api/packing/calculate", json=[
        {"id": 1, "width": 10, "height": 10, "length": 10, "weight": 5}
    ])
    assert response.status_code == 200
    assert response.json()["boxes_required"] == 1

def test_api_rejects_negative_dimension():
    response = client.post("/api/packing/calculate", json=[
        {"id": 1, "width": -1, "height": 10, "length": 10, "weight": 5}
    ])
    assert response.status_code == 422
