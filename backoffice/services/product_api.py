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
