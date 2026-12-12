"""Screen tests. The API is replaced by fixed answers, so no server is needed."""

from datetime import date, timedelta

import pytest
from streamlit.testing.v1 import AppTest

import api_client

OPTIONS = {
    "materials": [
        {"name": "Cotton velvet", "colours": ["Navy", "Sage"]},
        {"name": "Wool weave", "colours": ["Ochre"]},
    ],
    "limits": {
        "min_swatches_per_book": 1,
        "max_swatches_per_book": 20,
        "min_books": 10,
        "max_books": 5000,
    },
}

SWATCHES = [
    {"material": "Cotton velvet", "colour": "Navy"},
    {"material": "Cotton velvet", "colour": "Sage"},
    {"material": "Wool weave", "colour": "Ochre"},
]

# The figures drawn in the wireframe.
QUOTE = {
    "errors": [],
    "quote": {
        "breakdown": {
            "materials": 180.0,
            "worker_hours": 14.0,
            "worker_setup_hours": 1.5,
            "worker_cost": 308.0,
            "machine_hours": 9.0,
            "machine_setup_hours": 3.0,
            "machine_cost": 315.0,
            "base_cost": 803.0,
            "margin": 240.9,
            "price_before_shipping": 1043.9,
            "shipping": 45.0,
            "total": 1088.9,
            "production_days": 2,
            "lead_time_days": 5,
            "earliest_delivery": "2026-12-17",
            "worker_rate": 22,
            "machine_rate": 35,
            "margin_rate": 0.3,
            "shipping_per_order": 25,
            "shipping_per_book": 0.4,
            "worker_setup_minutes_per_swatch": 30,
            "machine_setup_minutes_per_swatch": 60,
            "shipping_days": 3,
        },
        "customer": {
            "quote_date": "2026-12-12",
            "swatches": SWATCHES,
            "books": 50,
            "price_before_shipping": 1043.9,
            "shipping": 45.0,
            "total": 1088.9,
            "date_required": "2027-01-20",
            "other_requirements": "Customer logo on cover",
        },
    },
}

ERRORS = {
    "errors": [
        "The minimum order is 10 books. You asked for 6.",
        "Wool weave in Ochre is in the book more than once.",
    ],
    "quote": None,
}


@pytest.fixture
def sent_orders(monkeypatch):
    """Fake a healthy API, and collect the orders the screen sends to it."""
    orders = []

    def fake_get_quote(order):
        orders.append(order)
        return QUOTE

    monkeypatch.setattr(api_client, "check_health", lambda: True)
    monkeypatch.setattr(api_client, "get_options", lambda: OPTIONS)
    monkeypatch.setattr(api_client, "get_quote", fake_get_quote)
    return orders


def start_app():
    app = AppTest.from_file("../frontend/app.py", default_timeout=10)
    return app.run()


def click(app, label):
    for button in app.button:
        if button.label == label:
            button.click().run()
            return
    raise AssertionError(f"There is no button called {label}")


def screen_text(app):
    """All the words on the screen, joined into one string."""
    elements = []
    for group in [app.title, app.subheader, app.markdown, app.caption,
                  app.text, app.error, app.success]:
        for element in group:
            elements.append(element.value)
    return "\n".join(elements)


def enter_wireframe_order(app):
    click(app, "+ Add swatch")
    click(app, "+ Add swatch")
    # Row 1 keeps the first material and colour: Cotton velvet, Navy.
    app.selectbox(key="colour_2_Cotton velvet").set_value("Sage")
    app.selectbox(key="material_3").set_value("Wool weave")
    app.number_input(key="books_input").set_value(50)
    app.date_input(key="date_input").set_value(date(2027, 1, 20))
    app.text_area(key="other_input").set_value("Customer logo on cover")
    app.run()


def test_order_screen_shows_the_materials_and_limit_hints(sent_orders):
    app = start_app()

    assert app.selectbox(key="material_1").options == ["Cotton velvet", "Wool weave"]
    text = screen_text(app)
    assert "max 20" in text
    assert "minimum 10" in text
    assert "1 swatch · 1 material · 1 colour" in text


def test_date_required_starts_30_days_from_today(sent_orders):
    app = start_app()

    assert app.date_input(key="date_input").value == date.today() + timedelta(days=30)


def test_colour_list_follows_the_material(sent_orders):
    app = start_app()

    app.selectbox(key="material_1").set_value("Wool weave").run()

    assert app.selectbox(key="colour_1_Wool weave").options == ["Ochre"]


def test_wireframe_order_shows_the_total(sent_orders):
    app = start_app()
    enter_wireframe_order(app)

    click(app, "Get quote")

    assert sent_orders[-1] == {
        "swatches": SWATCHES,
        "books": 50,
        "date_required": "2027-01-20",
        "other_requirements": "Customer logo on cover",
    }
    text = screen_text(app)
    assert "£1,088.90" in text
    assert "includes 1.5 h set-up (3 swatches × 30 min)" in text
    assert "Lead time: 5 days (2 production + 3 shipping)" in text


def test_rejected_order_shows_the_errors(sent_orders, monkeypatch):
    monkeypatch.setattr(api_client, "get_quote", lambda order: ERRORS)
    app = start_app()

    click(app, "Get quote")

    assert [error.value for error in app.error] == ERRORS["errors"]
    assert [button.label for button in app.button] == ["Back to order"]


def test_customer_view_does_not_show_the_margin(sent_orders):
    app = start_app()
    click(app, "Get quote")

    click(app, "Customer view")

    text = screen_text(app)
    assert "£1,088.90" in text
    assert "Margin" not in text
    assert "240.90" not in text
    assert "803.00" not in text


def test_going_back_keeps_what_was_typed(sent_orders):
    app = start_app()
    enter_wireframe_order(app)

    click(app, "Get quote")
    click(app, "Customer view")
    click(app, "Back to breakdown")
    click(app, "Edit order")

    assert app.selectbox(key="colour_2_Cotton velvet").value == "Sage"
    assert app.selectbox(key="material_3").value == "Wool weave"
    assert app.number_input(key="books_input").value == 50
    assert app.date_input(key="date_input").value == date(2027, 1, 20)
    assert app.text_area(key="other_input").value == "Customer logo on cover"


def test_removing_a_swatch_keeps_the_others(sent_orders):
    app = start_app()
    enter_wireframe_order(app)

    app.button(key="remove_1").click().run()
    click(app, "Get quote")

    assert sent_orders[-1]["swatches"] == SWATCHES[1:]


def test_starting_up_message_when_the_api_is_not_ready(sent_orders, monkeypatch):
    monkeypatch.setattr(api_client, "check_health", lambda: False)

    app = start_app()

    assert app.info[0].value == "The system is starting up, please wait a moment."
    assert [button.label for button in app.button] == ["Try again"]
