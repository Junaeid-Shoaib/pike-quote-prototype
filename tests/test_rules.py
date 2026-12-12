from datetime import date

from backend import rules

SETTINGS = {
    "min_swatches_per_book": 1,
    "max_swatches_per_book": 20,
    "min_books": 10,
    "max_books": 5000,
}

COLOURS_BY_MATERIAL = {
    "Cotton velvet": [
        "Navy", "Sage", "Charcoal", "Burgundy",
        "Teal", "Mustard", "Blush", "Forest green",
    ],
    "Wool weave": [
        "Ochre", "Charcoal", "Cream", "Rust",
        "Heather", "Moss", "Slate", "Oatmeal",
    ],
    "Linen blend": [
        "Natural", "Sage", "Navy", "White",
        "Stone", "Duck egg",
    ],
}

NAVY_VELVET = {"material": "Cotton velvet", "colour": "Navy"}

QUOTE_DATE = date(2026, 12, 12)


def make_swatches():
    # Every material in every colour above: 8 + 8 + 6 = 22 different swatches.
    swatches = []
    for material, colours in COLOURS_BY_MATERIAL.items():
        for colour in colours:
            swatches.append({"material": material, "colour": colour})
    return swatches


def test_good_order_has_no_messages():
    messages = rules.check_order([NAVY_VELVET], 50, SETTINGS, COLOURS_BY_MATERIAL)

    assert messages == []


def test_exactly_20_swatches_and_10_books_are_allowed():
    swatches = make_swatches()[:20]

    messages = rules.check_order(swatches, 10, SETTINGS, COLOURS_BY_MATERIAL)

    assert messages == []


def test_22_swatches_is_too_many():
    swatches = make_swatches()

    messages = rules.check_order(swatches, 50, SETTINGS, COLOURS_BY_MATERIAL)

    assert messages == ["A book can hold at most 20 swatches. This one has 22."]


def test_empty_book_is_too_few_swatches():
    messages = rules.check_order([], 50, SETTINGS, COLOURS_BY_MATERIAL)

    assert messages == ["A book needs at least 1 swatch. This one has 0."]


def test_6_books_is_too_few():
    messages = rules.check_order([NAVY_VELVET], 6, SETTINGS, COLOURS_BY_MATERIAL)

    assert messages == ["The minimum order is 10 books. You asked for 6."]


def test_exactly_5000_books_are_allowed():
    messages = rules.check_order([NAVY_VELVET], 5000, SETTINGS, COLOURS_BY_MATERIAL)

    assert messages == []


def test_5001_books_is_too_many():
    messages = rules.check_order([NAVY_VELVET], 5001, SETTINGS, COLOURS_BY_MATERIAL)

    assert messages == ["The maximum order is 5000 books. You asked for 5001."]


def test_repeated_swatch_is_reported_once():
    swatches = [NAVY_VELVET, NAVY_VELVET, NAVY_VELVET]

    messages = rules.check_order(swatches, 50, SETTINGS, COLOURS_BY_MATERIAL)

    assert messages == [
        "Cotton velvet in Navy is in the book more than once. "
        "Each swatch can appear only once."
    ]


def test_colour_not_offered_for_material():
    swatches = [{"material": "Wool weave", "colour": "Navy"}]

    messages = rules.check_order(swatches, 50, SETTINGS, COLOURS_BY_MATERIAL)

    assert messages == [
        "Wool weave is not offered in Navy. Choose from: "
        "Ochre, Charcoal, Cream, Rust, Heather, Moss, Slate, Oatmeal."
    ]


def test_every_broken_rule_is_listed():
    messages = rules.check_order([], 6, SETTINGS, COLOURS_BY_MATERIAL)

    assert len(messages) == 2


def test_14_december_is_too_soon():
    message = rules.check_date(date(2026, 12, 14), QUOTE_DATE, 5)

    assert message == "14/12/2026 is too soon. The earliest delivery is 17/12/2026."


def test_earliest_delivery_date_is_allowed():
    # 12 December plus 5 days.
    assert rules.check_date(date(2026, 12, 17), QUOTE_DATE, 5) is None


def test_20_january_is_fine():
    assert rules.check_date(date(2027, 1, 20), QUOTE_DATE, 5) is None
