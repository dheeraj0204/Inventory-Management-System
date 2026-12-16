"""Edge-case validation tests for Purchase Order service and status transitions."""

import pytest
from app.utils.validators import ValidationError


def test_po_zero_or_negative_quantity_rejected(test_procurement_service):
    with pytest.raises(ValidationError):
        test_procurement_service.create_purchase_order("PRD-1001", 0, "Buyer")
    with pytest.raises(ValidationError):
        test_procurement_service.create_purchase_order("PRD-1001", -5, "Buyer")


def test_po_unknown_product_rejected(test_procurement_service):
    with pytest.raises(ValidationError):
        test_procurement_service.create_purchase_order("PRD-9999", 10, "Buyer")


def test_completed_grn_po_cannot_be_modified(test_procurement_service):
    # PO-2026-103 is seeded as GRN Completed
    with pytest.raises(ValidationError):
        test_procurement_service.vendor_update_po_status("PO-2026-103", "Cancelled")
