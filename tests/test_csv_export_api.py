"""Tests for live Inventory CSV Export HTTP endpoint."""

from web_app import create_app


def test_csv_export_returns_valid_headers_and_rows():
    client = create_app().test_client()
    r = client.get("/api/exports/csv/inventory")
    assert r.status_code == 200
    assert "text/csv" in r.content_type
    text = r.get_data(as_text=True)
    assert "Product ID,Product Name,Category,SKU,Warehouse Bin" in text
    assert "PRD-1001" in text
