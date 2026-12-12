import os
from pathlib import Path

import requests
from dotenv import load_dotenv


ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / "backoffice" / ".env")

BASE_URL = os.getenv(
    "PRODUCT_API_URL",
    "http://localhost:5001"
).rstrip("/")


def fetch_data(path, params=None):
    """Send a GET request to the Product API."""

    try:
        response = requests.get(
            BASE_URL + path,
            params=params,
            timeout=5
        )

        if response.status_code == 404:
            return {"error": "Product not found"}

        response.raise_for_status()

        return response.json()

    except requests.Timeout:
        return {"error": "Product API request timed out"}

    except requests.RequestException:
        return {"error": "Product API is unavailable"}

    except ValueError:
        return {"error": "Invalid API response"}


def list_products(query="", limit=20, offset=0):
    """Get a page of products from the external API."""

    if not 1 <= limit <= 100 or offset < 0:
        return {"error": "Invalid pagination parameters"}

    return fetch_data(
        "/api/v1/products",
        params={
            "q": query,
            "limit": limit,
            "offset": offset
        }
    )


def get_product_details(product_id):
    """Get details for a specific product."""

    if type(product_id) is not int or product_id <= 0:
        return {"error": "Invalid product ID"}

    return fetch_data(
        f"/api/v1/products/{product_id}"
    )

