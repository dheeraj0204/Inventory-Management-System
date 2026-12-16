"""Tests verifying real-time User-to-Vendor Inventory Sync and Proactive Vendor Shipments."""


class TestVendorPortalSync:
    """Ensures every item created or updated by Users fetches immediately in the Vendor Portal."""

    def test_user_created_item_immediately_syncs_to_vendor_feed(
        self,
        test_product_service,
        test_vendor_portal_service,
    ):
        # User creates a new low-stock product
        created = test_product_service.create_product(
            {
                "name": "Laser Micrometer Sensor",
                "category": "Electronics",
                "sku": "ELEC-LSR-77",
                "quantity": 2,
                "unit_price": 9500.0,
                "reorder_level": 8,
                "supplier_name": "Zenith Photonics",
                "storage_bin": "WH-A-02 (Precision Instruments)",
            },
            change_reason="User added critical sensor",
        )

        # Vendor immediately fetches live feed
        feed = test_vendor_portal_service.get_vendor_dashboard_feed()
        synced_ids = {item["product_id"]: item for item in feed["inventory_items"]}

        assert created.product_id in synced_ids
        synced_item = synced_ids[created.product_id]
        assert synced_item["name"] == "Laser Micrometer Sensor"
        assert synced_item["quantity"] == 2
        assert synced_item["urgency"] == "HIGH"
        assert synced_item["suggested_restock_qty"] > 0
        assert "Zenith Photonics" in feed["suppliers"]

    def test_vendor_proactive_shipment_enters_po_pipeline(
        self,
        test_vendor_portal_service,
        test_procurement_service,
    ):
        po = test_vendor_portal_service.submit_proactive_vendor_shipment(
            product_id="PRD-1004",
            dispatch_qty=14,
            vendor_actor="VisionTech Supply Desk",
            tracking_code="TRK-FAST-777",
            vendor_notes="Proactive low-stock replenishment",
        )
        assert po.status == "Vendor Dispatched"
        assert po.ordered_qty == 14
        assert po.tracking_code == "TRK-FAST-777"

        all_pos = test_procurement_service.list_purchase_orders()
        assert any(p.po_number == po.po_number for p in all_pos)
