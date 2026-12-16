"""End-to-end ERP workflow tests: PO -> Vendor Dispatch -> GRN Quality Gate -> Transfers -> Stocktake -> Quarantine."""

import pytest
from app.utils.validators import ValidationError


class TestERPWorkflows:
    """Verifies transactional integrity and Poka-Yoke controls across all ERP modules."""

    def test_po_to_vendor_dispatch_to_grn_partial_reject_flow(
        self,
        test_product_service,
        test_procurement_service,
        test_grn_service,
        test_warehouse_service,
        test_tqm_service,
    ):
        before = test_product_service.get_product_by_id("PRD-1004")
        start_qty = before.quantity

        # 1. Procurement raises PO
        po = test_procurement_service.create_purchase_order(
            product_id="PRD-1004",
            ordered_qty=10,
            requested_by="Rohan (Procurement)",
            notes="Urgent microscope restock",
        )
        assert po.status == "Sent to Vendor"

        # 2. Vendor accepts and dispatches PO
        dispatched = test_procurement_service.vendor_update_po_status(
            po_number=po.po_number,
            new_status="Vendor Dispatched",
            tracking_code="TRK-99911",
            vendor_notes="Shipped via air cargo",
        )
        assert dispatched.status == "Vendor Dispatched"
        assert dispatched.tracking_code == "TRK-99911"

        # 3. GRN Poka-Yoke balance check blocks mismatched quantities
        with pytest.raises(ValidationError):
            test_grn_service.record_grn_inspection(
                product_id="PRD-1004",
                received_qty=10,
                accepted_qty=8,
                rejected_qty=1,  # 8 + 1 != 10
                storage_bin="WH-A-02 (Precision Instruments)",
                inspector="Dr. Neha",
                po_number=po.po_number,
            )

        # 4. Valid GRN inspection: 8 accepted, 2 rejected
        grn = test_grn_service.record_grn_inspection(
            product_id="PRD-1004",
            received_qty=10,
            accepted_qty=8,
            rejected_qty=2,
            storage_bin="WH-A-02 (Precision Instruments)",
            inspector="Dr. Neha",
            po_number=po.po_number,
            remarks="2 units had cracked objective lens",
        )
        assert grn.quality_status == "Partial Reject"

        # Verify ONLY accepted_qty (+8) entered usable stock
        after = test_product_service.get_product_by_id("PRD-1004")
        assert after.quantity == start_qty + 8
        assert after.storage_bin == "WH-A-02 (Precision Instruments)"

        # Verify rejected_qty (2) logged in quarantine & defects, and PO marked GRN Completed
        q_logs = test_warehouse_service.list_damaged_logs()
        assert any(q.product_id == "PRD-1004" and q.quantity == 2 for q in q_logs)

        pos = test_procurement_service.list_purchase_orders()
        updated_po = [p for p in pos if p.po_number == po.po_number][0]
        assert updated_po.status == "GRN Completed"

    def test_bin_transfer_dispatch_negative_guard_and_customer_return(
        self,
        test_product_service,
        test_warehouse_service,
    ):
        p0 = test_product_service.get_product_by_id("PRD-1001")
        q0 = p0.quantity

        # 1. Bin transfer updates storage_bin without altering quantity
        test_warehouse_service.execute_transfer_or_dispatch(
            product_id="PRD-1001",
            transfer_type="BIN_TRANSFER",
            to_location="WH-A-02 (Precision Instruments)",
            quantity=5,
            handled_by="Vikram",
        )
        p1 = test_product_service.get_product_by_id("PRD-1001")
        assert p1.quantity == q0
        assert p1.storage_bin == "WH-A-02 (Precision Instruments)"

        # 2. Outbound Sales Dispatch exceeding stock is blocked by Poka-Yoke
        with pytest.raises(ValidationError):
            test_warehouse_service.execute_transfer_or_dispatch(
                product_id="PRD-1001",
                transfer_type="SALES_DISPATCH",
                to_location="Client Corp",
                quantity=q0 + 50,
                handled_by="Karan",
            )

        # 3. Valid Sales Dispatch decrements stock
        test_warehouse_service.execute_transfer_or_dispatch(
            product_id="PRD-1001",
            transfer_type="SALES_DISPATCH",
            to_location="Client Corp",
            quantity=5,
            handled_by="Karan",
        )
        assert test_product_service.get_product_by_id("PRD-1001").quantity == q0 - 5

        # 4. Customer Return increments stock
        test_warehouse_service.execute_transfer_or_dispatch(
            product_id="PRD-1001",
            transfer_type="CUSTOMER_RETURN",
            to_location="WH-A-02 (Precision Instruments)",
            quantity=2,
            handled_by="Karan",
        )
        assert test_product_service.get_product_by_id("PRD-1001").quantity == q0 - 3

    def test_stocktake_variance_reconciliation_and_damaged_quarantine(
        self,
        test_product_service,
        test_warehouse_service,
    ):
        # Stocktake reconciliation
        stk = test_warehouse_service.record_stocktake_reconciliation(
            product_id="PRD-1002",
            physical_qty=50,
            auditor="Ananya",
            auto_reconcile=True,
            notes="Annual physical verification",
        )
        assert test_product_service.get_product_by_id("PRD-1002").quantity == 50
        assert stk.physical_qty == 50

        # Quarantine write-off deducts stock and calculates financial loss
        prod = test_product_service.get_product_by_id("PRD-1002")
        qrn = test_warehouse_service.record_damaged_or_expired_stock(
            product_id="PRD-1002",
            issue_type="Expired",
            quantity=4,
            disposition="Scrapped / Write-Off",
            reported_by="Vikram",
            reason="Shelf life exceeded",
        )
        assert qrn.financial_loss == round(4 * prod.unit_price, 2)
        assert test_product_service.get_product_by_id("PRD-1002").quantity == 46
