"""Edge-case validation tests for warehouse bin transfers, dispatches, and returns."""

import pytest
from app.utils.validators import ValidationError


def test_invalid_transfer_type_rejected(test_warehouse_service):
    with pytest.raises(ValidationError):
        test_warehouse_service.execute_transfer_or_dispatch("PRD-1001", "UNKNOWN_MODE", "WH-B-01", 2, "Vikram")


def test_blank_destination_rejected(test_warehouse_service):
    with pytest.raises(ValidationError):
        test_warehouse_service.execute_transfer_or_dispatch("PRD-1001", "BIN_TRANSFER", "   ", 2, "Vikram")


def test_bin_transfer_exceeding_stock_rejected(test_product_service, test_warehouse_service):
    qty = test_product_service.get_product_by_id("PRD-1001").quantity
    with pytest.raises(ValidationError):
        test_warehouse_service.execute_transfer_or_dispatch("PRD-1001", "BIN_TRANSFER", "WH-B-01", qty + 100, "Vikram")
