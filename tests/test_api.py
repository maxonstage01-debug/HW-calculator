import pytest
from fastapi.testclient import TestClient

from app import app


client = TestClient(app)


@pytest.mark.parametrize(
    ("operation", "a", "b", "result"),
    [
        ("add", 8, 2, 10),
        ("subtract", 8, 2, 6),
        ("multiply", 8, 2, 16),
        ("divide", 8, 2, 4),
        ("divide", 1, 4, 0.25),
        ("modulo", 17, 5, 2),
        ("modulo", -7, 3, 2),
    ],
)
def test_calculate_operations(operation, a, b, result):
    response = client.post(
        "/calculate", json={"operation": operation, "a": a, "b": b}
    )

    assert response.status_code == 200
    assert response.json() == {"result": result}


def test_health_returns_default_version(monkeypatch):
    monkeypatch.delenv("APP_VERSION", raising=False)

    assert client.get("/health").json() == {"status": "ok", "version": "dev"}


def test_health_returns_configured_version(monkeypatch):
    monkeypatch.setenv("APP_VERSION", "1.2.3")

    assert client.get("/health").json() == {"status": "ok", "version": "1.2.3"}


@pytest.mark.parametrize(
    "payload",
    [
        {"operation": "power", "a": 2, "b": 3},
        {"operation": "add", "a": "2", "b": 3},
        {"operation": "add", "a": True, "b": 3},
        {"operation": "add", "a": 2},
        {"operation": "add", "a": 2, "b": 3, "extra": 4},
    ],
)
def test_invalid_payload_returns_422(payload):
    assert client.post("/calculate", json=payload).status_code == 422


def test_division_by_zero_returns_422():
    response = client.post("/calculate", json={"operation": "divide", "a": 1, "b": 0})

    assert response.status_code == 422


def test_non_finite_result_returns_422():
    response = client.post(
        "/calculate", json={"operation": "multiply", "a": 1e308, "b": 1e308}
    )

    assert response.status_code == 422


def test_out_of_range_integer_returns_422():
    response = client.post(
        "/calculate", json={"operation": "add", "a": 10**400, "b": 1}
    )

    assert response.status_code == 422


def test_modulo_zero():
    payload = {"operation": "modulo", "a": 9, "b": 0}
    assert client.post("/calculate", json=payload).status_code == 422


def test_invalid_input_not_reflected():
    response = client.post("/calculate", json={"unexpected": "private-value"})
    assert response.status_code == 422
    assert "private-value" not in response.text


def test_out_of_range_json_float():
    response = client.post(
        "/calculate", content='{"operation":"add","a":1e999,"b":1}',
        headers={"Content-Type": "application/json"},
    )
    assert response.status_code == 422
