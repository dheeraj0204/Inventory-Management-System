"""Tests for Item Master storage_bin and low-stock filtering via REST API."""

from web_app import create_app


def test_products_api_storage_bin_and_low_stock_filters():
    client = create_app().test_client()
    r_low = client.get("/api/products?low_stock=1")
    assert r_low.status_code == 200
    prods = r_low.get_json()["products"]
    assert all(p["is_low_stock"] is True for p in prods)

    r_sum = client.get("/api/inventory/summary")
    assert r_sum.status_code == 200
    bins = r_sum.get_json()["bin_breakdown"]
    assert len(bins) >= 1
