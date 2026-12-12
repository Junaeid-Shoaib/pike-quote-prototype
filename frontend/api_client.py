"""Every HTTP call to the backend is in this file."""

import os

import httpx

API_URL = os.environ.get("API_URL", "http://localhost:8000")


def check_health():
    """Return True if the API answers, False if it is not ready."""
    try:
        response = httpx.get(f"{API_URL}/health")
    except httpx.HTTPError:
        return False
    return response.status_code == 200


def get_options():
    response = httpx.get(f"{API_URL}/options")
    response.raise_for_status()
    return response.json()


def get_quote(order):
    response = httpx.post(f"{API_URL}/quote", json=order)
    response.raise_for_status()
    return response.json()
