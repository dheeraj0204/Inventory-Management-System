"""Tests for Vendor Partner Portal supplier filtering and search queries."""


def test_vendor_feed_supplier_and_search_filtering(test_vendor_portal_service):
    apex_feed = test_vendor_portal_service.get_vendor_dashboard_feed(vendor_filter="Apex Metrology")
    assert len(apex_feed["inventory_items"]) >= 1
    assert all("apex metrology" in i["supplier_name"].lower() for i in apex_feed["inventory_items"])

    search_feed = test_vendor_portal_service.get_vendor_dashboard_feed(search_query="Microscope")
    assert len(search_feed["inventory_items"]) == 1
    assert search_feed["inventory_items"][0]["product_id"] == "PRD-1004"
