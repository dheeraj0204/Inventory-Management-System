"""Edge-case tests for Physical Stocktaking & Reconciliation service."""

import pytest
from app.utils.validators import ValidationError


def test_negative_physical_count_rejected(test_warehouse_service):
    with pytest.raises(ValidationError):
        test_warehouse_service.record_stocktake_reconciliation("PRD-1001", -3, "Auditor")


def test_unreconciled_audit_preserves_existing_system_stock(test_product_service, test_warehouse_service):
    orig = test_product_service.get_product_by_id("PRD-1001").quantity
    audit = test_warehouse_service.record_stocktake_reconciliation(
        product_id="PRD-1001",
        physical_qty=orig + 7,
        auditor="Ananya",
        auto_reconcile=False,
        notes="Observation only pending recount",
    )
    assert audit.variance == 7
    assert audit.reconciled is False
    assert test_product_service.get_product_by_id("PRD-1001").quantity == orig
