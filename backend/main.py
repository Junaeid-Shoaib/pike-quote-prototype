"""The HTTP API. It reads the data, then calls the rules and pricing modules."""

import os
from contextlib import asynccontextmanager
from datetime import date, timedelta

from fastapi import Depends, FastAPI
from pydantic import BaseModel

from backend import db, pricing, rules

# Settings the designer sees in the breakdown, under the same names.
SETTINGS_SHOWN = [
    "worker_rate",
    "machine_rate",
    "shipping_per_order",
    "shipping_per_book",
    "worker_setup_minutes_per_swatch",
    "machine_setup_minutes_per_swatch",
    "shipping_days",
]


# These classes describe the shape of the input only. Limits are checked in rules.py.
class Swatch(BaseModel):
    material: str
    colour: str


class QuoteRequest(BaseModel):
    swatches: list[Swatch]
    books: int
    date_required: date
    other_requirements: str = ""


def get_db_path():
    # Read each time it is needed, so that tests can change it.
    return os.environ.get("DB_PATH", db.DEFAULT_DB_PATH)


def get_today():
    return date.today()


@asynccontextmanager
async def lifespan(app):
    # Code before "yield" runs once, before the first request is accepted.
    db.build_database(get_db_path())
    yield


app = FastAPI(lifespan=lifespan)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/options")
def options():
    return db.get_options(get_db_path())


def get_colours_by_material(db_path):
    colours_by_material = {}
    for material in db.get_options(db_path)["materials"]:
        colours_by_material[material["name"]] = material["colours"]
    return colours_by_material


@app.post("/quote")
def quote(order: QuoteRequest, today: date = Depends(get_today)):
    db_path = get_db_path()
    settings = db.get_settings(db_path)
    material_costs = db.get_material_costs(db_path)
    colours_by_material = get_colours_by_material(db_path)

    # The rules and pricing modules expect plain dictionaries.
    swatches = [swatch.model_dump() for swatch in order.swatches]

    errors = rules.check_order(swatches, order.books, settings, colours_by_material)
    if errors:
        return {"errors": errors, "quote": None}

    # The date is checked after pricing, because it needs the lead time.
    price = pricing.price_order(swatches, order.books, settings, material_costs)
    lead_time = price["lead_time_days"]

    date_error = rules.check_date(order.date_required, today, lead_time)
    if date_error:
        return {"errors": [date_error], "quote": None}

    # Internal figures, for the designer only.
    breakdown = dict(price)
    breakdown["earliest_delivery"] = today + timedelta(days=lead_time)
    # Not called "margin", because that name already holds the amount in pounds.
    breakdown["margin_rate"] = settings["margin"]
    for name in SETTINGS_SHOWN:
        breakdown[name] = settings[name]

    # Only what is listed here reaches the customer view.
    customer = {
        "quote_date": today,
        "swatches": swatches,
        "books": order.books,
        "price_before_shipping": price["price_before_shipping"],
        "shipping": price["shipping"],
        "total": price["total"],
        "date_required": order.date_required,
        "other_requirements": order.other_requirements,
    }

    return {"errors": [], "quote": {"breakdown": breakdown, "customer": customer}}
