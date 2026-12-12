"""The screens. They only display what the API returns: no rules or pricing."""

from datetime import date, timedelta

import streamlit as st

import api_client


# Formatting


def money(amount):
    return f"£{amount:,.2f}"


def number(value):
    # "g" drops a trailing ".0", so 14.0 is shown as 14.
    return f"{value:g}"


def uk_date(text):
    # The API sends dates as text, such as "2027-01-20".
    return date.fromisoformat(text).strftime("%d/%m/%Y")


def plural(count, word):
    if count == 1:
        return f"{count} {word}"
    if word.endswith("ch"):
        return f"{count} {word}es"
    return f"{count} {word}s"


def amount_line(label, amount, bold=False):
    text = money(amount)
    if bold:
        label = f"**{label}**"
        text = f"**{text}**"
    left, right = st.columns([3, 1])
    left.markdown(label)
    right.markdown(text)


# What is remembered between screens
#
# Streamlit forgets a widget's value once the widget is no longer drawn. So the
# order is copied into our own session state values when "Get quote" is clicked.


def set_up_state():
    if "screen" in st.session_state:
        return
    st.session_state.screen = "order"
    st.session_state.rows = [{"id": 1, "material": None, "colour": None}]
    st.session_state.next_id = 2
    st.session_state.books = None
    st.session_state.date_required = date.today() + timedelta(days=30)
    st.session_state.other_requirements = ""
    st.session_state.quote = None


# Button actions. Streamlit runs these before it redraws the screen.


def go_to(screen):
    st.session_state.screen = screen


def add_swatch():
    row = {"id": st.session_state.next_id, "material": None, "colour": None}
    st.session_state.rows.append(row)
    st.session_state.next_id += 1


def remove_swatch(row):
    st.session_state.rows.remove(row)


def colour_key(row_id, material):
    # The material is part of the key, so a new material gets a new colour list.
    return f"colour_{row_id}_{material}"


def request_quote():
    for row in st.session_state.rows:
        material = st.session_state[f"material_{row['id']}"]
        row["material"] = material
        row["colour"] = st.session_state[colour_key(row["id"], material)]

    st.session_state.books = st.session_state.books_input
    st.session_state.date_required = st.session_state.date_input
    st.session_state.other_requirements = st.session_state.other_input

    # Clear any old quote, so the result screen asks the API again.
    st.session_state.quote = None
    go_to("result")


def saved_order():
    """The saved order, in the shape the API expects."""
    swatches = []
    for row in st.session_state.rows:
        swatches.append({"material": row["material"], "colour": row["colour"]})

    return {
        "swatches": swatches,
        "books": st.session_state.books,
        "date_required": st.session_state.date_required.isoformat(),
        "other_requirements": st.session_state.other_requirements,
    }


# Screen 1: the order


def position_of(value, choices):
    if value in choices:
        return choices.index(value)
    return 0


def show_swatch_row(row, colours_by_material):
    """Draw one swatch row and return the material and colour chosen."""
    materials = list(colours_by_material)
    left, middle, right = st.columns([4, 4, 1], vertical_alignment="bottom")

    material = left.selectbox(
        "Material",
        materials,
        index=position_of(row["material"], materials),
        key=f"material_{row['id']}",
    )
    colours = colours_by_material[material]
    colour = middle.selectbox(
        "Colour",
        colours,
        index=position_of(row["colour"], colours),
        key=colour_key(row["id"], material),
    )
    right.button(
        "✕",
        key=f"remove_{row['id']}",
        help="Remove swatch",
        on_click=remove_swatch,
        args=(row,),
    )
    return material, colour


def show_order_screen():
    options = api_client.get_options()
    limits = options["limits"]
    colours_by_material = {}
    for material in options["materials"]:
        colours_by_material[material["name"]] = material["colours"]

    st.subheader("New quote")
    st.markdown("**Swatches in each book**")
    st.caption(f"max {limits['max_swatches_per_book']}")

    chosen = []
    for row in st.session_state.rows:
        chosen.append(show_swatch_row(row, colours_by_material))

    st.button("+ Add swatch", on_click=add_swatch)

    # A set keeps only one of each value, so repeats are not counted.
    materials = set()
    colours = set()
    for material, colour in chosen:
        materials.add(material)
        colours.add(colour)
    st.caption(
        f"{plural(len(set(chosen)), 'swatch')} · "
        f"{plural(len(materials), 'material')} · "
        f"{plural(len(colours), 'colour')}"
    )

    # The limits are hints only. The API does all the checking.
    books = st.session_state.books
    if books is None:
        books = limits["min_books"]
    st.number_input("Number of books", value=books, step=1, key="books_input")
    st.caption(f"minimum {limits['min_books']}")

    st.date_input(
        "Date required",
        value=st.session_state.date_required,
        format="DD/MM/YYYY",
        key="date_input",
    )
    st.text_area(
        "Other requirements",
        value=st.session_state.other_requirements,
        key="other_input",
    )
    st.button("Get quote", type="primary", on_click=request_quote)


# Screen 2: errors, or the breakdown for the designer


def show_errors(errors):
    st.subheader("Quote not possible yet")
    st.markdown("Fix these and try again:")
    for message in errors:
        st.error(message)
    st.button("Back to order", on_click=go_to, args=("order",))


def show_breakdown(breakdown, customer):
    books = customer["books"]
    swatches = plural(len(customer["swatches"]), "swatch")

    st.subheader("Quote breakdown")
    st.caption("Internal: not shown to the customer. All figures are estimates.")

    amount_line(
        f"Materials ({plural(books, 'book')} × {swatches})", breakdown["materials"]
    )
    amount_line(
        f"Worker time ({number(breakdown['worker_hours'])} h × "
        f"{money(breakdown['worker_rate'])})",
        breakdown["worker_cost"],
    )
    st.caption(
        f"includes {number(breakdown['worker_setup_hours'])} h set-up "
        f"({swatches} × {number(breakdown['worker_setup_minutes_per_swatch'])} min)"
    )
    amount_line(
        f"Machine time ({number(breakdown['machine_hours'])} h × "
        f"{money(breakdown['machine_rate'])})",
        breakdown["machine_cost"],
    )
    st.caption(
        f"includes {number(breakdown['machine_setup_hours'])} h set-up "
        f"({swatches} × {number(breakdown['machine_setup_minutes_per_swatch'])} min)"
    )
    st.divider()
    amount_line("Base cost", breakdown["base_cost"], bold=True)
    amount_line(
        f"Margin ({number(breakdown['margin_rate'] * 100)}% markup on cost)",
        breakdown["margin"],
    )
    amount_line(
        "Price before shipping", breakdown["price_before_shipping"], bold=True
    )
    amount_line(
        f"Shipping ({money(breakdown['shipping_per_order'])} + "
        f"{books} × {money(breakdown['shipping_per_book'])})",
        breakdown["shipping"],
    )
    st.divider()
    amount_line("Total (ex VAT)", breakdown["total"], bold=True)

    # Two spaces before the new line make Markdown start a new line.
    st.success(
        f"Lead time: {plural(breakdown['lead_time_days'], 'day')} "
        f"({breakdown['production_days']} production + "
        f"{breakdown['shipping_days']} shipping)  \n"
        f"Earliest delivery {uk_date(breakdown['earliest_delivery'])} · "
        f"Required {uk_date(customer['date_required'])} ✓"
    )

    left, right = st.columns(2)
    left.button("Edit order", on_click=go_to, args=("order",))
    right.button("Customer view", type="primary", on_click=go_to, args=("customer",))


def show_result_screen():
    if st.session_state.quote is None:
        st.session_state.quote = api_client.get_quote(saved_order())

    result = st.session_state.quote
    if result["errors"]:
        show_errors(result["errors"])
    else:
        show_breakdown(result["quote"]["breakdown"], result["quote"]["customer"])


# Screen 3: the customer quote. It is only given the customer section.


def show_customer_screen(customer):
    st.subheader("Quotation")
    st.caption(f"Date: {uk_date(customer['quote_date'])}")

    st.markdown("**Your order**")
    st.markdown(
        f"{plural(customer['books'], 'sample book')}, each with "
        f"{plural(len(customer['swatches']), 'swatch')}:"
    )
    for swatch in customer["swatches"]:
        st.markdown(f"- {swatch['material']}, {swatch['colour']}")
    if customer["other_requirements"]:
        # st.text shows what was typed exactly, without reading it as Markdown.
        st.text(f"Other requirements: {customer['other_requirements']}")

    st.divider()
    amount_line("Price", customer["price_before_shipping"])
    amount_line("Shipping", customer["shipping"])
    st.divider()
    amount_line("Total (ex VAT)", customer["total"], bold=True)
    st.markdown(f"Delivery by {uk_date(customer['date_required'])}")
    st.caption("Prices exclude VAT. All figures are estimates.")

    st.button("Back to breakdown", on_click=go_to, args=("result",))


def show_starting_up():
    st.info("The system is starting up, please wait a moment.")
    # Clicking any button reruns this file, which checks the API again.
    st.button("Try again")


def main():
    st.set_page_config(page_title="Pike Textiles sample book quote")
    set_up_state()
    st.caption("Pike Textiles · Sample book quote")

    if not api_client.check_health():
        show_starting_up()
    elif st.session_state.screen == "order":
        show_order_screen()
    elif st.session_state.screen == "result":
        show_result_screen()
    else:
        show_customer_screen(st.session_state.quote["quote"]["customer"])


main()
