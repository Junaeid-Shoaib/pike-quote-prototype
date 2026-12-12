# UI sketch

![UI sketch of the five screens](ui-sketch.png)

All prices, rates and limits shown in the sketch are invented estimates, not Pike data.

## 1. Configure order

The designer picks a material and colour for each swatch, and can add or remove swatches. The colour list shows only the colours offered for the chosen material. The screen counts the swatches, materials and colours in the book and shows the limits. The designer then enters the number of books, the date required and any other requirements, and selects "Get quote".

Covers: FR-1, FR-2, FR-3, FR-4.

## 2a. Rules not met

Shown instead of a quote when the order breaks a rule. Each broken rule is listed in plain English, for example too many swatches, too few books or the same swatch twice. The date is checked only after the other rules pass. If it is too soon, the message gives the earliest delivery date. "Back to order" returns to screen 1.

Covers: FR-5, FR-9.

## 2b. Cost breakdown (designer only)

Shows materials, worker time, machine time, margin, shipping and total, with the set-up hours under worker and machine time. It also shows the lead time, the earliest delivery date and the date required. The designer can edit the order or open the customer view.

Covers: FR-6, FR-7, FR-8, FR-9, FR-10.

## 3. Customer quote

A summary for the customer: the swatches, number of books, other requirements, price, shipping, total, quote date and date required. It shows no internal costs, margin or earliest delivery date.

Covers: FR-11. It also shows the other requirements (FR-4).

## 4. Admin (not built)

Shows how a maintainer might edit prices, rates and limits. Not all stored values are shown. The screen is not part of the prototype: in the prototype these values are changed in the seed file.

Covers: FR-15 (not built).

## Requirements with no screen

- FR-12 (saved quotes) and FR-13 (PDF or email) are not being built.
- FR-14 (data held in SQLite) is handled by the backend.

## Build notes

- **Set-up time (FR-7).** Screen 2b shows set-up hours as part of the worker and machine hours, not as an extra charge. The backend needs to return them separately so the screen can show them.
- **Going back.** "Back to order" and "Edit order" must keep what the designer typed. Streamlit reruns the page on each action, so check this when building the screens.
