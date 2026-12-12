"""Hours, lead time and cost of an order (BR-4 and BR-6 to BR-9)."""

import math


def estimate_hours(swatches, books, settings):
    # Set-up is done once for each different swatch (complexity).
    # Making is done for every swatch in every book (volume).
    swatches_made = len(swatches) * books

    worker_setup = len(swatches) * settings["worker_setup_minutes_per_swatch"]
    worker_making = swatches_made * settings["worker_minutes_per_swatch_made"]
    machine_setup = len(swatches) * settings["machine_setup_minutes_per_swatch"]
    machine_making = swatches_made * settings["machine_minutes_per_swatch_made"]

    # Rounded here so that hours x rate matches the hours shown on screen,
    # and so that tiny float errors are not carried forward.
    return {
        "worker_hours": round((worker_setup + worker_making) / 60, 2),
        "worker_setup_hours": round(worker_setup / 60, 2),
        "machine_hours": round((machine_setup + machine_making) / 60, 2),
        "machine_setup_hours": round(machine_setup / 60, 2),
    }


def production_days(worker_hours, machine_hours, settings):
    worker_days = worker_hours / settings["worker_hours_per_day"]
    machine_days = machine_hours / settings["machine_hours_per_day"]

    # Workers and machines work at the same time, so the slower one decides.
    return math.ceil(max(worker_days, machine_days))


def material_cost(swatches, books, material_costs):
    cost_per_book = 0
    for swatch in swatches:
        cost_per_book += material_costs[swatch["material"]]

    return round(cost_per_book * books, 2)


def price_order(swatches, books, settings, material_costs):
    hours = estimate_hours(swatches, books, settings)

    materials = material_cost(swatches, books, material_costs)
    worker_cost = round(hours["worker_hours"] * settings["worker_rate"], 2)
    machine_cost = round(hours["machine_hours"] * settings["machine_rate"], 2)
    base_cost = round(materials + worker_cost + machine_cost, 2)

    margin = round(base_cost * settings["margin"], 2)
    price_before_shipping = round(base_cost + margin, 2)

    # No margin is added to shipping (BR-8).
    shipping = round(
        settings["shipping_per_order"] + books * settings["shipping_per_book"], 2
    )
    total = round(price_before_shipping + shipping, 2)

    days_to_make = production_days(
        hours["worker_hours"], hours["machine_hours"], settings
    )
    lead_time = days_to_make + settings["shipping_days"]

    return {
        "materials": materials,
        "worker_hours": hours["worker_hours"],
        "worker_setup_hours": hours["worker_setup_hours"],
        "worker_cost": worker_cost,
        "machine_hours": hours["machine_hours"],
        "machine_setup_hours": hours["machine_setup_hours"],
        "machine_cost": machine_cost,
        "base_cost": base_cost,
        "margin": margin,
        "price_before_shipping": price_before_shipping,
        "shipping": shipping,
        "total": total,
        "production_days": days_to_make,
        "lead_time_days": lead_time,
    }
