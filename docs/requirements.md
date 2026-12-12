# Pike sample book quoting: requirements

## 1. Problem statement

A Pike designer needs to quote for upholstery sample books made up of chosen fabric swatches. The price depends on materials, colours, number of books, complexity, and worker and machine time, and the order must also be possible to make by the date required. Working this out by hand is likely to be slow and inconsistent. This tool lets the designer configure an order, check it against the business rules and produce a quote with margin and shipping added.

## 2. Users

| User | What they need |
|---|---|
| Pike designer (main user) | Configure a sample book, see at once if it breaks a rule, understand the cost and give the customer a price. |
| Price and rule maintainer | Change material prices, rates, margin and limits without changing code. |
| Customer (receives the quote) | A clear summary of what they are getting, the total price, shipping and the date. They do not use the app and should not see internal costs or margin. |

## 3. Functional requirements

Priority uses MoSCoW: Must, Should, Could. "Build" shows what the prototype will include.

### Configure

| ID | Requirement | Priority | Build |
|---|---|---|---|
| FR-1 | The designer can add swatches to a book, each being a material and a colour chosen from the available list. | Must | Yes |
| FR-2 | The app shows the number of distinct swatches, materials and colours in the book. | Should | Yes |
| FR-3 | The designer can enter the number of books and the date required. | Must | Yes |
| FR-4 | The designer can enter other requirements as free text, shown on the quote but not priced. | Should | Yes |
| FR-5 | The app checks the order against all business rules and lists each broken rule in plain English. No quote is issued while any rule is broken. | Must | Yes |

### Price

| ID | Requirement | Priority | Build |
|---|---|---|---|
| FR-6 | The app calculates material cost from the swatches and number of books. | Must | Yes |
| FR-7 | The app calculates worker and machine cost from estimated hours, including set-up time for complexity. | Must | Yes |
| FR-8 | The app adds margin, then shipping, to give the total price. | Must | Yes |
| FR-9 | The app estimates the lead time and compares it with the date required. | Must | Yes |

### Quote

| ID | Requirement | Priority | Build |
|---|---|---|---|
| FR-10 | The designer sees a cost breakdown: materials, worker time, machine time, margin, shipping and total, with the rates used. | Must | Yes |
| FR-11 | The app shows a customer view of the quote: order details, price before shipping, shipping, total, quote date and date required, with no internal costs or margin. | Must | Yes |
| FR-12 | Each quote is saved with a reference number and can be looked up later. | Could | No |
| FR-13 | The quote can be downloaded as a PDF or emailed. | Could | No |

### Admin

| ID | Requirement | Priority | Build |
|---|---|---|---|
| FR-14 | Materials, colours, costs, margin, shipping charges and rule limits are held in SQLite, built from a seed file in the repository at startup. | Must | Yes |
| FR-15 | The maintainer can edit prices and rules on an admin screen. | Could | No |

## 4. Business rules

The limits and formulas below are invented examples. Numbers and rates are stored as data, not written into the code.

| ID | Rule |
|---|---|
| BR-1 | A book holds between 1 and 20 distinct swatches. A swatch is one material in one colour, and cannot be repeated in a book. |
| BR-2 | A swatch's colour must be one offered for its material. |
| BR-3 | An order is between 10 and 5000 books. All books in an order are identical. |
| BR-4 | Lead time is production days plus shipping days. Production days are the larger of (worker hours ÷ worker hours available per day) and (machine hours ÷ machine hours available per day), rounded up. |
| BR-5 | The date required must be no earlier than the quote date plus the lead time. |
| BR-6 | Material cost is the sum, over the swatches in a book, of the cost per swatch of that material, multiplied by the number of books. |
| BR-7 | Worker and machine hours are each a set-up time per distinct swatch (complexity) plus a time per swatch made (volume). Cost is hours multiplied by the hourly rate. |
| BR-8 | Total = (materials + worker cost + machine cost) × (1 + margin) + shipping. No margin is added to shipping. |
| BR-9 | Shipping is a fixed charge per order plus a charge per book. |

## 5. Non-functional requirements

| ID | Area | Requirement |
|---|---|---|
| NFR-1 | Usability | A new user can produce a quote in under five minutes without training. |
| NFR-2 | Usability | Error messages say what is wrong and what the limit is. |
| NFR-3 | Performance | Once the app is running, a quote appears within two seconds. The first visit after an idle period may take around a minute on Render's free tier. |
| NFR-4 | Maintainability | Changing a price or limit means editing the seed file and restarting, with no code change. |
| NFR-5 | Maintainability | The Streamlit frontend uses only the HTTP API, so it can be replaced. |
| NFR-6 | Maintainability | Costing and rule logic has pytest tests with numbers that can be checked by hand. |
| NFR-7 | Security | The API listens only on localhost inside the container and validates all input. No personal data is stored. |
| NFR-8 | Scalability | The prototype serves a few users at once in one container. The separate API allows it to be hosted separately later. |
| NFR-9 | Usability | The app is web-based and runs in a browser with nothing to install for the user. |
| NFR-10 | Maintainability | Rule checks and costing logic are only in the backend. The interface holds no rules or costs. |
| NFR-11 | Maintainability | At least one user interface screen is coded and has an automated test. |
| NFR-12 | Delivery | The app can be run from a Dockerfile or a single `uv run` command, and is deployed at a public link. |

## 6. Assumptions

- **All cost figures, rates, margins, shipping charges, capacities and rule limits are invented estimates, not Pike data.**
- Prices are in pounds sterling and exclude VAT.
- Lead time counts calendar days and ignores other orders already in the queue.
- The designer enters the order on the customer's behalf.
- The public demo has no login, so it must hold no real Pike or customer data.
- The database is rebuilt at startup, so anything added while the app runs would be lost.
- Margin is applied as a markup on cost: price = cost × (1 + margin).

## 7. Out of scope

Login and user accounts, admin screens, saved quotes and history, PDF or email, taking orders or payments, stock levels, production scheduling, VAT, other currencies and links to Pike's existing systems.

## 8. Open questions for Pike

1. How do you quote today, and which part takes longest or goes wrong most often?
2. What limits really apply: swatches per book, colours, minimum or maximum order?
3. What makes a book complex or costly: number of materials, colour variety, swatch size, binding or finishing?
4. Is margin fixed or does it vary by customer or order size, and is it applied to shipping too?
5. How often do customers come back for a revised quote, and what usually changes?

## 9. Traceability

Every sentence of `docs/brief.md`, with long sentences split into parts. File and folder names are where each deliverable will live; most do not exist yet.

| Ref | Brief text | Covered by |
|---|---|---|
| S1 | "This scenario is a simplified version of the Configure-Price-Quote elements of the intended Digital Decision Support system for Pike Textiles." | Context. Deliverable: `docs/requirements.md` (section 1) |
| S2 | "A customer has asked Pike Textiles to quote for a set of swatches to form a sample book for the upholstery of a three-piece suite of furniture." | FR-1, FR-11, BR-1 |
| S3a | "Using a web-based application," | NFR-9. Deliverables: `frontend/`, `backend/` |
| S3b | "the Pike designer should be able to specify the materials, the number and variety of colours for the set of swatches," | FR-1, FR-2, BR-1, BR-2 |
| S3c | "the number of sample books, date required, and any other requirements." | FR-3, FR-4, BR-3, BR-5 |
| S4 | "The system should then calculate a cost for the order based on materials, volume and complexity of the job, including worker and machine time." | FR-6, FR-7, FR-9, BR-4, BR-6, BR-7 |
| S5 | "The system should then issue a proposed quote adding a suitable margin to the base price and shipping cost." | FR-5, FR-8, FR-10, FR-11, BR-8, BR-9 |
| S6 | "Please can you:" | Introduces requests 1 to 5 |
| 1 | "Produce a list of potential requirements for this app" | Deliverable: `docs/requirements.md` |
| 2 | "Produce an architectural diagram" | Deliverable: `docs/architecture` |
| 3 | "Sketch a user interface design for the app" | Deliverable: `docs/ui-sketch/` |
| 4a | "Code and test at least one user interface screen of this prototype app" | NFR-6, NFR-11. Deliverables: `frontend/`, `tests/` |
| 4b | "(you may use any programming language of your choice, and can estimate values for materials, machine and people time, job complexity, etc)." | FR-14. Deliverables: `docs/requirements.md` (section 6), seed file |
| 5a | "Ensure your design is able to sensibly separate configuration and costing logic rules (e.g. there may be a constraint on how many distinct swatches can be contained in a single sample book) and costing data (e.g. specific costs of materials) from the interface," | FR-14, BR-1, NFR-4, NFR-5, NFR-10. Deliverables: `backend/`, `frontend/`, seed file, `docs/design.md` |
| 5b | "and describe how this might be achieved at scale." | NFR-8. Deliverable: `docs/design.md` |
| D1 | "If you use AI to assist, please disclose this, and provide us with the name of the AI tool(s) used and all prompts used." | Deliverable: `docs/ai-disclosure.md` |
| D2a | "Please send us your documents," | Deliverable: `docs/` in the Zip file |
| D2b | "code" | Deliverables: `backend/`, `frontend/`, `tests/`, `pyproject.toml` in the Zip file |
| D2c | "and a working executable" | NFR-12. Deliverables: `Dockerfile`, `README.md` |
| D2d | "as a Zip file by email to me before midnight on 15 December 2026 for discussion at an online interview on either 17 or 18 December 2026." | Deliverable: submission email with Zip file attached |
| D3a | "In the email please also send a link to a GitHub repository for your code" | Deliverables: GitHub repository, link in the email |
| D3b | "and a live link to your (deployed) code." | NFR-12. Deliverables: Render deployment, link in the email |
