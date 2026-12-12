from backend import pricing

# Test data is written out here, so editing the seed file does not break these tests.
SETTINGS = {
    "worker_rate": 22,
    "machine_rate": 35,
    "margin": 0.30,
    "shipping_per_order": 25,
    "shipping_per_book": 0.40,
    "shipping_days": 3,
    "worker_setup_minutes_per_swatch": 30,
    "worker_minutes_per_swatch_made": 5,
    "machine_setup_minutes_per_swatch": 60,
    "machine_minutes_per_swatch_made": 2.4,
    "worker_hours_per_day": 7.5,
    "machine_hours_per_day": 8,
}

MATERIAL_COSTS = {"Cotton velvet": 1.30, "Wool weave": 1.00}

# The order drawn in the wireframe.
SWATCHES = [
    {"material": "Cotton velvet", "colour": "Navy"},
    {"material": "Cotton velvet", "colour": "Sage"},
    {"material": "Wool weave", "colour": "Ochre"},
]


def test_hours_for_wireframe_order():
    hours = pricing.estimate_hours(SWATCHES, 50, SETTINGS)

    # Worker: 3 x 30 min set-up, plus 3 x 50 x 5 min making.
    # Machine: 3 x 60 min set-up, plus 3 x 50 x 2.4 min making.
    assert hours == {
        "worker_hours": 14,
        "worker_setup_hours": 1.5,
        "machine_hours": 9,
        "machine_setup_hours": 3,
    }


def test_hours_are_rounded_to_2_decimal_places():
    hours = pricing.estimate_hours(SWATCHES[:1], 10, SETTINGS)

    # 30 + 10 x 5 = 80 min = 1.3333... hours
    assert hours["worker_hours"] == 1.33


def test_lead_time_uses_worker_days_when_they_are_longer():
    # 16 / 7.5 = 2.13, rounded up to 3, plus 3 shipping days.
    assert pricing.lead_time_days(16, 8, SETTINGS) == 6


def test_lead_time_uses_machine_days_when_they_are_longer():
    # 25 / 8 = 3.125, rounded up to 4, plus 3 shipping days.
    assert pricing.lead_time_days(7.5, 25, SETTINGS) == 7


def test_price_for_wireframe_order():
    quote = pricing.price_order(SWATCHES, 50, SETTINGS, MATERIAL_COSTS)

    assert quote == {
        "materials": 180.00,
        "worker_hours": 14,
        "worker_setup_hours": 1.5,
        "worker_cost": 308.00,
        "machine_hours": 9,
        "machine_setup_hours": 3,
        "machine_cost": 315.00,
        "base_cost": 803.00,
        "margin": 240.90,
        "price_before_shipping": 1043.90,
        "shipping": 45.00,
        "total": 1088.90,
        "lead_time_days": 5,
    }
