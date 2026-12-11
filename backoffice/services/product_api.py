"""Checks product identifiers against the external Product API."""
import requests

from config import PRODUCT_API_URL


class ProductAPIError(Exception):
    """The Product API could not be reached or answered with an error."""


def product_exists(product_id):
    """Return True if the Product API knows this product id."""
    url = "{}/api/v1/products/{}".format(PRODUCT_API_URL, product_id)
    try:
        response = requests.get(url, timeout=5)
    except requests.RequestException:
        raise ProductAPIError("The Product API is unreachable")
    if response.status_code == 404:
        return False
    if response.status_code != 200:
        raise ProductAPIError(
            "The Product API answered with error {}".format(
                response.status_code))
    return True


def list_products():
    """Return {product id: product name} for the products in the Product API."""
    url = "{}/api/v1/products?limit=100".format(PRODUCT_API_URL)
    try:
        response = requests.get(url, timeout=5)
        response.raise_for_status()
        data = response.json()
    except (requests.RequestException, ValueError):
        raise ProductAPIError("The Product API is unreachable")
    if isinstance(data, dict):
                data = data.get("results", [])
    return {product["id"]: product["name"] for product in data}