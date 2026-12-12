# Pike sample book quoting: design

This note covers point 5 of the brief: how the rules and costing data are kept apart from the interface, and how this could work at scale. The component diagrams are in `docs/architecture.md`.

## 1. Three layers

| Layer | Files | What it does |
|---|---|---|
| Data | `backend/seed.sql`, read by `backend/db.py` | Holds materials, colours, costs, rates, margin, shipping charges, capacities and rule limits. |
| Logic | `backend/rules.py`, `backend/pricing.py` | Checks the configuration rules and calculates the cost. |
| Interface | `frontend/app.py`, `frontend/api_client.py` | Takes the order and shows the result. |

`backend/main.py` joins them: it reads the data, passes it to the logic and returns the answer over HTTP.

**Data.** Rule limits and costs live in SQLite. The database is deleted and rebuilt from `seed.sql` every time the API starts, so the seed file in the repository is the one source of truth.

**Logic.** The rules and pricing modules are plain functions. They are given the settings, costs and colours as arguments, and never read the database or the screen. This lets them be tested with a few numbers written in the test file. The data holds the numbers, while the code holds the rules and formulas themselves. A new price or limit needs no code, but a new kind of rule does.

**Interface.** Streamlit only talks to the API. It shows limits as hints, but the backend does all the checking, so an order that breaks a rule is refused however it was sent. The backend also decides what the customer sees: it builds a separate customer section with no costs or margin, and the customer screen is given only that section. `GET /options` never sends rates or margin. The quote response does include them in the cost breakdown, because the user of this app is the Pike designer.

### Example: raising the swatch limit

To allow 24 swatches in a book instead of 20, change one line in `seed.sql`:

```sql
('max_swatches_per_book', 24),
```

Then restart the app. No application code changes: the rules module checks against 24 and the order screen shows "max 24". In a container the seed file is part of the image, so a restart means rebuilding the image, and on Render it means pushing the change and redeploying. Two tests in `test_api.py` and `test_db.py` check the current seed values, so their expected 20 would need changing too.

## 2. At scale

None of this is built in the prototype.

- **A hosted database with versioned price lists.** Each price list (material costs, rates, margin and shipping charges) has an effective date and is never overwritten. Each saved quote records which price list it used, so an old quote can be explained and reproduced. It should also record the versions of the rule limits, production times and formulas, because changing any of these can change a quote.
- **An admin screen behind a login.** Roles control who can quote, who can propose a price change and who can approve it. A change takes effect only after approval, with a record of who made it. Before going live, each change would be checked (for example, nothing missing and no minimum above its maximum) and tried on test quotes.
- **Rules as data.** Limits move from the settings list into a rules table, with effective dates like prices. If rules multiply or start to depend on each other, a rules engine or decision tables would let Pike staff read and maintain them.
- **A separate estimate module** for hours and lead time, fed by real machine and worker capacity and the order queue. It can then improve without changing how prices are calculated.
- **The API as its own service.** Other frontends, such as a customer portal or Pike's existing systems, can then use the same rules and prices. The API would then need its own login, and a customer portal must be sent only the customer section, because `/quote` currently returns the internal breakdown too.
- **Health checks and separate services.** The platform can then restart whichever part fails. Today both parts share one container, so if the API stopped while Streamlit kept running, the screen would show "starting up" and nothing would restart the API.

## 3. Known limitations

- **Data resets when Render restarts.** The database is rebuilt at every startup, so anything added while the app ran would be lost. Quotes are not saved.
- **No login.** The public demo must hold no real Pike or customer data.
- **Lead time ignores the queue.** It assumes the whole daily capacity is free for this order, and counts calendar days.
- **Margin is applied as a markup.** Price is cost × (1 + margin), so a 30% markup is about 23% of the price before shipping.
- **All figures are invented.** Prices, rates, times, capacities and limits are assumptions, not Pike data.

## 4. Testing

There are 39 automated tests.

| Kind | Files | Tests | What they cover |
|---|---|---|---|
| Unit | `test_rules.py`, `test_pricing.py`, `test_db.py` | 23 | Each rule, including its boundaries (10 and 5000 books, 20 swatches, the earliest date). Hours, production days and the price of a worked order. Building the database from the seed file. |
| API | `test_api.py` | 7 | A full quote with the real seed data and a fixed quote date, broken rules, badly shaped input, the health check and that `/options` has no margin. |
| Screen | `test_frontend.py` | 9 | The order form, the breakdown, errors, the customer view having no margin, keeping what was typed, removing a swatch and the "starting up" message. The API is replaced by fixed answers. |

To run them:

```sh
uv run pytest
```
