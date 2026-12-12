from datetime import date

import pytest
from fastapi.testclient import TestClient

from backend.main import app, get_today

# The order drawn in the wireframe.
ORDER = {
    "swatches": [
        {"material": "Cotton velvet", "colour": "Navy"},
        {"material": "Cotton velvet", "colour": "Sage"},
        {"material": "Wool weave", "colour": "Ochre"},
    ],
    "books": 50,
    "date_required": "2027-01-20",
    "other_requirements": "Customer logo on cover",
}


def fixed_today():
    return date(2026, 12, 12)


@pytest.fixture
def client(tmp_path, monkeypatch):
    # These tests use the real seed data, in a temporary database file.
    monkeypatch.setenv("DB_PATH", str(tmp_path / "test.db"))
    app.dependency_overrides[get_today] = fixed_today

    # "with" runs the startup code, which builds the database.
    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()


def test_health_is_ok(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_options_include_the_limits_but_not_the_margin(client):
    options = client.get("/options").json()

    assert options["limits"] == {
        "min_swatches_per_book": 1,
        "max_swatches_per_book": 20,
        "min_books": 10,
        "max_books": 5000,
    }
    assert "margin" not in str(options)


def test_wireframe_order_is_quoted(client):
    response = client.post("/quote", json=ORDER)

    assert response.status_code == 200
    body = response.json()
    assert body["errors"] == []
    assert body["quote"]["customer"]["total"] == 1088.90
    assert body["quote"]["breakdown"]["lead_time_days"] == 5


def test_quote_has_the_figures_the_screens_need(client):
    quote = client.post("/quote", json=ORDER).json()["quote"]

    assert quote["customer"]["quote_date"] == "2026-12-12"

    breakdown = quote["breakdown"]
    assert breakdown["worker_rate"] == 22
    assert breakdown["machine_rate"] == 35
    assert breakdown["margin_rate"] == 0.30
    assert breakdown["margin"] == 240.90
    assert breakdown["shipping_per_order"] == 25
    assert breakdown["shipping_per_book"] == 0.40
    assert breakdown["worker_setup_minutes_per_swatch"] == 30
    assert breakdown["machine_setup_minutes_per_swatch"] == 60
    assert breakdown["shipping_days"] == 3
    assert breakdown["production_days"] == 2


def test_6_books_returns_errors_and_no_quote(client):
    response = client.post("/quote", json={**ORDER, "books": 6})

    assert response.status_code == 200
    assert response.json() == {
        "errors": ["The minimum order is 10 books. You asked for 6."],
        "quote": None,
    }


def test_14_december_is_too_soon(client):
    response = client.post("/quote", json={**ORDER, "date_required": "2026-12-14"})

    assert response.status_code == 200
    assert response.json() == {
        "errors": [
            "14/12/2026 is too soon. The earliest delivery is 17/12/2026."
        ],
        "quote": None,
    }


def test_books_that_are_not_a_number_are_rejected(client):
    response = client.post("/quote", json={**ORDER, "books": "abc"})

    assert response.status_code == 422
