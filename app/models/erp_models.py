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
