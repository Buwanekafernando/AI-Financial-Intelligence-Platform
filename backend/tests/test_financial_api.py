import json
from decimal import Decimal

import pytest
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)
URL = "/api/v1/financial/calculate"
DATA = dict(revenue=100, cost_of_goods_sold=40, operating_expenses=25, interest_expense=5, taxes=6)
PROFITS = ("gross_profit", "operating_profit", "net_profit")
MARGINS = tuple(name + "_margin" for name in PROFITS)


def test_root():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"message": "Welcome to the Financial Analysis API!"}


def test_health():
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    assert response.json() == {
        "status": "healthy", "service": "financial-intelligence-api", "version": app.version
    }


@pytest.mark.parametrize("values, expected", [
    (DATA, (60, 35, 24, 60, 35, 24)),
    (dict(DATA, revenue=20), (-20, -45, -56, -100, -225, -280)),
    (dict(DATA, revenue=0), (-40, -65, -76, None, None, None)),
    (dict.fromkeys(DATA, 0), (0, 0, 0, None, None, None)),
    (dict.fromkeys(DATA, 0) | {"revenue": 100, "cost_of_goods_sold": 100}, (0,) * 6),
    (dict(DATA, revenue="200.0000"), (160, 135, 124, 80, 67.5, 62)),
])
def test_calculate(values, expected):
    response = client.post(URL, json=values)
    assert response.status_code == 200
    body = response.json()
    assert body == dict(zip(PROFITS + MARGINS, expected))
    assert all(v is None or type(v) in (int, float) for v in body.values())


@pytest.mark.parametrize("field", DATA)
def test_required_and_nonnegative(field):
    payload = DATA.copy()
    del payload[field]
    for invalid in (payload, dict(DATA, **{field: -1})):
        response = client.post(URL, json=invalid)
        assert response.status_code == 422
        assert response.json()["detail"][0]["loc"] == ["body", field]


@pytest.mark.parametrize("value", [
    None, True, False, [], {}, "invalid", "1_00", "NaN", "Infinity", "-Infinity",
    "0.00001", "10000000000000000", "9999999999999999.99991", "1e1000000",
])
def test_invalid_amount(value):
    response = client.post(URL, json=dict(DATA, revenue=value))
    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["body", "revenue"]


@pytest.mark.parametrize("token", ["NaN", "Infinity", "-Infinity", "1.00000000000000001"])
def test_invalid_raw_token(token):
    response = post_token(token)
    assert response.status_code == 422


def post_token(token):
    payload = json.dumps(dict(DATA, revenue="TOKEN")).replace('"TOKEN"', token)
    return client.post(URL, content=payload, headers={"Content-Type": "application/json"})


def test_exact_numeric_boundary_round_trip():
    response = post_token("9999999999999999.9999")
    assert response.status_code == 200
    assert json.loads(response.text, parse_float=Decimal)["net_profit"] == Decimal("9999999999999923.9999")


def test_unknown_field():
    response = client.post(URL, json=dict(DATA, tax=7))
    assert response.status_code == 422
    assert response.json()["detail"][0]["type"] == "extra_forbidden"


def test_unsupported_method():
    assert client.get(URL).status_code == 405
