"""The business rules an order must pass (BR-1 to BR-3 and BR-5)."""

from datetime import timedelta


def check_order(swatches, books, settings, colours_by_material):
    messages = []
    messages += check_swatch_count(swatches, settings)
    messages += check_duplicates(swatches)
    messages += check_colours(swatches, colours_by_material)
    messages += check_books(books, settings)
    return messages


def check_swatch_count(swatches, settings):
    count = len(swatches)
    minimum = settings["min_swatches_per_book"]
    maximum = settings["max_swatches_per_book"]

    if count < minimum:
        return [f"A book needs at least {minimum} swatch. This one has {count}."]
    if count > maximum:
        return [f"A book can hold at most {maximum} swatches. This one has {count}."]
    return []


def check_duplicates(swatches):
    seen = []
    repeated = []
    for swatch in swatches:
        if swatch in seen and swatch not in repeated:
            repeated.append(swatch)
        seen.append(swatch)

    messages = []
    for swatch in repeated:
        messages.append(
            f"{swatch['material']} in {swatch['colour']} is in the book more "
            "than once. Each swatch can appear only once."
        )
    return messages


def check_colours(swatches, colours_by_material):
    messages = []
    for swatch in swatches:
        material = swatch["material"]
        colour = swatch["colour"]

        if material not in colours_by_material:
            choices = ", ".join(colours_by_material)
            messages.append(f"{material} is not a material. Choose from: {choices}.")
        elif colour not in colours_by_material[material]:
            choices = ", ".join(colours_by_material[material])
            messages.append(
                f"{material} is not offered in {colour}. Choose from: {choices}."
            )
    return messages


def check_books(books, settings):
    minimum = settings["min_books"]
    maximum = settings["max_books"]

    if books < minimum:
        return [f"The minimum order is {minimum} books. You asked for {books}."]
    if books > maximum:
        return [f"The maximum order is {maximum} books. You asked for {books}."]
    return []


def check_date(date_required, quote_date, lead_time_days):
    """Return a message if the date is too soon, or None if it is fine."""
    earliest = quote_date + timedelta(days=lead_time_days)

    if date_required < earliest:
        return (
            f"{date_required:%d/%m/%Y} is too soon. "
            f"The earliest delivery is {earliest:%d/%m/%Y}."
        )
    return None
