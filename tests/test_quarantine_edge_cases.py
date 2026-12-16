"""Edge-case tests for Damaged, Expired, and Obsolete Quarantine Write-Offs."""

import pytest
from app.utils.validators import ValidationError


def test_quarantine_zero_quantity_rejected(test_warehouse_service):
    with pytest.raises(ValidationError):
        test_warehouse_service.record_damaged_or_expired_stock("PRD-1001", "Damaged", 0, "Quarantined", "QA")


def test_quarantine_exceeding_active_stock_blocked(test_product_service, test_warehouse_service):
    qty = test_product_service.get_product_by_id("PRD-1001").quantity
    with pytest.raises(ValidationError):
        test_warehouse_service.record_damaged_or_expired_stock("PRD-1001", "Obsolete", qty + 1, "Quarantined", "QA")
