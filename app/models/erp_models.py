"""ERP Domain Models for Purchase Orders, GRN Inspection, Warehouse Transfers, Stocktaking, and Quarantine."""

from dataclasses import dataclass, asdict
from typing import Any, Dict, Optional
import sqlite3


@dataclass
class PurchaseOrder:
    """Represents a Purchase Order (PO) between Procurement/Users and Vendors."""
    po_number: str
    product_id: str
    product_name: str
    sku: str
    vendor_name: str
    ordered_qty: int
    unit_price: float
    status: str  # 'Sent to Vendor', 'Vendor Accepted', 'Vendor Dispatched', 'GRN Completed', 'Cancelled'
    requested_by: str
    expected_date: str
    vendor_notes: str = ""
    tracking_code: str = ""
    created_at: str = ""
    updated_at: str = ""
    id: Optional[int] = None

    @property
    def total_amount(self) -> float:
        return round(self.ordered_qty * self.unit_price, 2)

    def to_dict(self) -> Dict[str, Any]:
        d = asdict(self)
        d["total_amount"] = self.total_amount
        return d

    @classmethod
    def from_row(cls, row: sqlite3.Row) -> "PurchaseOrder":
        keys = row.keys()
        return cls(
            id=row["id"] if "id" in keys else None,
            po_number=row["po_number"],
            product_id=row["product_id"],
            product_name=row["product_name"] if "product_name" in keys else "",
            sku=row["sku"] if "sku" in keys else "",
            vendor_name=row["vendor_name"],
            ordered_qty=row["ordered_qty"],
            unit_price=row["unit_price"],
            status=row["status"],
            requested_by=row["requested_by"],
            expected_date=row["expected_date"] if "expected_date" in keys else "",
            vendor_notes=row["vendor_notes"] if "vendor_notes" in keys else "",
            tracking_code=row["tracking_code"] if "tracking_code" in keys else "",
            created_at=row["created_at"] if "created_at" in keys else "",
            updated_at=row["updated_at"] if "updated_at" in keys else "",
        )


@dataclass
class GRNInspection:
    """Goods Receipt Note (GRN) & TQM Quality Gate record."""
    grn_number: str
    po_number: str
    product_id: str
    product_name: str
    vendor_name: str
    received_qty: int
    accepted_qty: int
    rejected_qty: int
    quality_status: str  # 'Passed', 'Partial Reject', 'Rejected'
    storage_bin: str
    inspector: str
    remarks: str = ""
    created_at: str = ""
    id: Optional[int] = None

    def to_dict(self) -> Dict[str, Any]:
        d = asdict(self)
        d["acceptance_rate"] = round((self.accepted_qty / self.received_qty) * 100, 1) if self.received_qty > 0 else 0.0
        return d

    @classmethod
    def from_row(cls, row: sqlite3.Row) -> "GRNInspection":
        keys = row.keys()
        return cls(
            id=row["id"] if "id" in keys else None,
            grn_number=row["grn_number"],
            po_number=row["po_number"] if "po_number" in keys else "",
            product_id=row["product_id"],
            product_name=row["product_name"] if "product_name" in keys else "",
            vendor_name=row["vendor_name"] if "vendor_name" in keys else "",
            received_qty=row["received_qty"],
            accepted_qty=row["accepted_qty"],
            rejected_qty=row["rejected_qty"],
            quality_status=row["quality_status"],
            storage_bin=row["storage_bin"],
            inspector=row["inspector"],
            remarks=row["remarks"] if "remarks" in keys else "",
            created_at=row["created_at"] if "created_at" in keys else "",
        )


@dataclass
class WarehouseTransfer:
    """Multi-location warehouse stock transfer, dispatch, or return record."""
    transfer_code: str
    product_id: str
    product_name: str
    transfer_type: str  # 'BIN_TRANSFER', 'SALES_DISPATCH', 'DEPT_ISSUE', 'CUSTOMER_RETURN'
    from_location: str
    to_location: str
    quantity: int
    handled_by: str
    reference_note: str = ""
    created_at: str = ""
    id: Optional[int] = None

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_row(cls, row: sqlite3.Row) -> "WarehouseTransfer":
        keys = row.keys()
        return cls(
            id=row["id"] if "id" in keys else None,
            transfer_code=row["transfer_code"],
            product_id=row["product_id"],
            product_name=row["product_name"] if "product_name" in keys else "",
            transfer_type=row["transfer_type"],
            from_location=row["from_location"],
            to_location=row["to_location"],
            quantity=row["quantity"],
            handled_by=row["handled_by"],
            reference_note=row["reference_note"] if "reference_note" in keys else "",
            created_at=row["created_at"] if "created_at" in keys else "",
        )


@dataclass
class StocktakeAudit:
    """Physical stocktaking cycle count and system variance reconciliation record."""
    audit_code: str
    product_id: str
    product_name: str
    system_qty: int
    physical_qty: int
    variance: int
    reconciled: bool
    auditor: str
    notes: str = ""
    created_at: str = ""
    id: Optional[int] = None

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_row(cls, row: sqlite3.Row) -> "StocktakeAudit":
        keys = row.keys()
        return cls(
            id=row["id"] if "id" in keys else None,
            audit_code=row["audit_code"],
            product_id=row["product_id"],
            product_name=row["product_name"] if "product_name" in keys else "",
            system_qty=row["system_qty"],
            physical_qty=row["physical_qty"],
            variance=row["variance"],
            reconciled=bool(row["reconciled"]),
            auditor=row["auditor"],
            notes=row["notes"] if "notes" in keys else "",
            created_at=row["created_at"] if "created_at" in keys else "",
        )


@dataclass
class DamagedStockLog:
    """Damaged, Expired, or Obsolete stock quarantine and write-off log."""
    record_code: str
    product_id: str
    product_name: str
    issue_type: str  # 'Damaged', 'Expired', 'Obsolete', 'GRN_Rejected'
    quantity: int
    financial_loss: float
    disposition: str  # 'Quarantined', 'Return to Vendor', 'Scrapped / Write-Off'
    reported_by: str
    reason: str = ""
    created_at: str = ""
    id: Optional[int] = None

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_row(cls, row: sqlite3.Row) -> "DamagedStockLog":
        keys = row.keys()
        return cls(
            id=row["id"] if "id" in keys else None,
            record_code=row["record_code"],
            product_id=row["product_id"],
            product_name=row["product_name"] if "product_name" in keys else "",
            issue_type=row["issue_type"],
            quantity=row["quantity"],
            financial_loss=row["financial_loss"],
            disposition=row["disposition"],
            reported_by=row["reported_by"],
            reason=row["reason"] if "reason" in keys else "",
            created_at=row["created_at"] if "created_at" in keys else "",
        )
