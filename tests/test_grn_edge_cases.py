"""Edge-case Poka-Yoke tests for Goods Receipt Note (GRN) Quality Inspection Gate."""

import pytest
from app.utils.validators import ValidationError


def test_grn_zero_received_rejected(test_grn_service):
    with pytest.raises(ValidationError):
        test_grn_service.record_grn_inspection("PRD-1001", 0, 0, 0, "WH-A-01", "QA")


def test_grn_negative_accepted_or_rejected_blocked(test_grn_service):
    with pytest.raises(ValidationError):
        test_grn_service.record_grn_inspection("PRD-1001", 10, -1, 11, "WH-A-01", "QA")


def test_grn_full_rejection_adds_zero_to_stock(test_product_service, test_grn_service):
    before = test_product_service.get_product_by_id("PRD-1001").quantity
    grn = test_grn_service.record_grn_inspection(
        product_id="PRD-1001",
        received_qty=6,
        accepted_qty=0,
        rejected_qty=6,
        storage_bin="QA-HOLD-01 (GRN Inspection Bay)",
        inspector="Dr. Neha",
        remarks="Entire batch failed calibration tolerance",
    )
    assert grn.quality_status == "Rejected"
    assert test_product_service.get_product_by_id("PRD-1001").quantity == before
