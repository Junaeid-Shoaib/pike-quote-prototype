# Pike sample book quote

A prototype for Pike Textiles. A designer chooses the fabric swatches for an upholstery sample book, the number of books and the date required. The app checks the order against the rules, estimates the cost and produces a quote with margin and shipping.

All cost figures, rates and limits are invented assumptions. They are held in `backend/seed.sql`.

The app has two parts: a FastAPI backend (rules and pricing) and a Streamlit frontend (screens only). The frontend talks to the backend only through the HTTP API.

**Live app:** https://pike-quote-prototype.onrender.com/

The first load can take about a minute, because the free hosting stops the app when it is not being used.

## Run with uv

You need [uv](https://docs.astral.sh/uv/getting-started/installation/). Run these commands from the project folder. uv installs Python and the packages the first time.

One command starts both parts:

```sh
uv run ./start.sh
```

This needs macOS or Linux. On Windows, use two terminals or Docker.

Or use two terminals. In the first, start the API:

```sh
uv run uvicorn backend.main:app --port 8000
```

In the second, start the frontend:

```sh
uv run streamlit run frontend/app.py
```

Then open http://localhost:8501. Press Ctrl+C to stop.

## Run with Docker

Build the image:

```sh
docker build -t pike-quote .
```

Run it:

```sh
docker run --rm -p 8501:8501 pike-quote
```

Then open http://localhost:8501. Only the frontend is reachable from outside the container.

## Run the tests

```sh
uv run pytest
```
