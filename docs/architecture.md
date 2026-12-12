# Pike sample book quoting: architecture

## 1. Components

```mermaid
flowchart TD
    designer["Pike designer (web browser)"]
    seed["Seed file in the repository"]

    subgraph container["One Docker container on Render"]
        script["Start script<br/>API first, then Streamlit"]
        ui["Streamlit frontend<br/>UI only, public port"]

        subgraph backend["FastAPI backend, localhost:8000 only"]
            routes["API routes<br/>GET /options and quote request<br/>validate shape, order the checks"]
            rules["Rules module<br/>BR-1, BR-2, BR-3, BR-5"]
            pricing["Pricing module<br/>BR-4, BR-6 to BR-9"]
            data["Data-access module"]
        end

        db[("SQLite<br/>rule limits and cost data")]
    end

    designer -->|"HTTPS"| ui
    ui -->|"HTTP"| routes
    routes --> rules
    routes --> pricing
    routes --> data
    data --> db
    seed -->|"FastAPI builds the database at startup"| db
    script -.->|"1. starts"| backend
    script -.->|"2. starts"| ui
```

## 2. One quote request

```mermaid
sequenceDiagram
    actor D as Designer
    participant S as Streamlit
    participant A as API routes
    participant R as Rules module
    participant P as Pricing module

    D->>S: Open the app
    S->>A: GET /options
    alt API is not ready
        S-->>D: Show a "starting up" message
    else API is ready
        A-->>S: Materials, their colours and rule limits
        S-->>D: Show the order form
    end

    D->>S: Enter swatches, books, date and other requirements
    S->>A: HTTP request with the order
    A->>A: Check the shape of the input with Pydantic

    alt Input has the wrong shape
        A-->>S: Validation errors
        S-->>D: Show what is wrong
    else Input has the right shape
        A->>R: Check BR-1 to BR-3
        R-->>A: List of broken rules
        alt One or more of BR-1 to BR-3 broken
            A-->>S: Broken rules, no quote
            S-->>D: Show each broken rule in plain English
        else BR-1 to BR-3 pass
            A->>P: Estimate hours, lead time and cost (BR-4, BR-6 to BR-9)
            P-->>A: Lead time, cost breakdown and total
            A->>R: Check BR-5 with today's date and the lead time
            R-->>A: Pass or broken rule
            alt BR-5 broken
                A-->>S: Broken rule, no quote
                S-->>D: Show the broken rule in plain English
            else BR-5 passes
                A-->>S: Quote response
                S-->>D: Show cost breakdown and customer view
            end
        end
    end
```

Only the API routes read data. They get it from SQLite through the data-access module and pass it to the rules and pricing modules.

## 3. Components and requirements

| Component | Responsibility | Requirement IDs |
|---|---|---|
| Streamlit frontend | Takes the order, shows broken rules, the cost breakdown and the customer view. Shows a "starting up" message if the API is not ready. Holds no rules or pricing. | FR-1, FR-2, FR-3, FR-4, FR-5, FR-10, FR-11, NFR-1, NFR-2, NFR-5, NFR-9, NFR-10, NFR-11 |
| API routes | Provide `GET /options` (materials, their colours and rule limits) and the quote request. Check the shape of the input, call the rules and pricing modules in order, return the response. | FR-1, FR-4, FR-5, NFR-5, NFR-7, NFR-8 |
| Rules module | Checks BR-1, BR-2, BR-3 and BR-5, and explains each broken one. | FR-5, FR-9, BR-1, BR-2, BR-3, BR-5, NFR-2, NFR-6, NFR-10 |
| Pricing module | Estimates hours and lead time, then calculates material, worker and machine costs, margin, shipping and total. | FR-6, FR-7, FR-8, FR-9, FR-10, BR-4, BR-6, BR-7, BR-8, BR-9, NFR-6, NFR-10 |
| Data-access module | The one place that reads options, rule limits and cost data from SQLite. | FR-1, FR-14, NFR-4 |
| SQLite and seed file | Hold materials, colours, costs, margin, shipping charges and rule limits. FastAPI rebuilds the database at startup. | FR-14, NFR-4 |
| Start script | Starts the API first, then Streamlit. | NFR-12 |
| Docker container on Render | Runs the app, with only the Streamlit port public. | NFR-3, NFR-7, NFR-8, NFR-9, NFR-12 |

FR-12, FR-13 and FR-15 are not being built, so no component covers them.

## 4. Design decisions

- **Shape and limits are separate.** Pydantic checks the shape of the input only, for example that the number of books is a whole number. Limits, such as the most swatches per book, are data held in SQLite and checked by the rules module.
- **The API route orders the checks.** It checks BR-1 to BR-3, then prices the order, then checks BR-5 using the lead time. The rules and pricing modules do not call each other. If any of BR-1 to BR-3 is broken, the order is not priced, so BR-5 is checked only after those are fixed.
- **The rules and pricing modules do not read the database.** They are plain functions that are given the settings, costs and colours they need. This means they can be tested without a database.
- **`GET /options` also returns the rule limits.** Streamlit can show them, such as "max 20", without holding its own copy. The backend still does all the checking.
- **The colour dropdown only shows colours for the chosen material.** Streamlit uses the list from `GET /options`. The rules module still checks BR-2, because a request can reach the API without using the dropdown.
- **The customer quote shows the date required.** The earliest delivery date is internal and appears only on the cost breakdown.
- **FastAPI builds the database on startup** from the seed file.
- **A start script runs the API first, then Streamlit.** The API may still not be ready when the first page loads, so Streamlit shows a "starting up" message.
- **The quote date is today's date**, set by the API. Tests pass in a fixed date, so their results do not change from day to day.

## 5. At scale

Hours and lead time would move out of the pricing module into their own estimate module. This is not part of the prototype.
