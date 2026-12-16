"""Procurement Service managing Purchase Orders (POs) between Users and Vendor Partners."""

import json
from typing import Any, Dict, List, Optional
from app.database.connection import DatabaseManager, db_manager
from app.database.schema import current_iso_time
from app.models.erp_models import PurchaseOrder
from app.models.product import Product
from app.utils.validators import ValidationError


class ProcurementService:
    """Handles Purchase Order creation, vendor dispatch updates, and replenishment pipeline."""

    def __init__(self, manager: DatabaseManager = db_manager):
        self.manager = manager

    def generate_next_po_number(self) -> str:
        """Generates sequential Purchase Order number (e.g., PO-2026-104)."""
        with self.manager.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) AS cnt FROM purchase_orders")
            cnt = cursor.fetchone()["cnt"]
            return f"PO-2026-{101 + cnt}"

    def list_purchase_orders(self, status_filter: str = "All", vendor_filter: str = "") -> List[PurchaseOrder]:
        """Lists purchase orders with optional status and vendor filtering."""
        query = "SELECT * FROM purchase_orders WHERE 1=1"
        params: List[Any] = []
        if status_filter and status_filter != "All":
            query += " AND status = ?"
            params.append(status_filter)
        if vendor_filter and vendor_filter.strip():
            query += " AND LOWER(vendor_name) LIKE ?"
            params.append(f"%{vendor_filter.strip().lower()}%")
        query += " ORDER BY id DESC"

        with self.manager.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(query, params)
            return [PurchaseOrder.from_row(r) for r in cursor.fetchall()]

    def create_purchase_order(
        self,
        product_id: str,
        ordered_qty: int,
        requested_by: str,
        expected_date: str = "2026-12-28",
        vendor_name: Optional[str] = None,
        unit_price: Optional[float] = None,
        notes: str = "",
    ) -> PurchaseOrder:
        """Creates a validated Purchase Order linked to an Item Master product."""
        if int(ordered_qty) <= 0:
            raise ValidationError("Ordered quantity must be strictly greater than 0.", field="ordered_qty")

        po_num = self.generate_next_po_number()
        now = current_iso_time()

        with self.manager.transaction() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM products WHERE product_id = ?", (product_id,))
            prod_row = cursor.fetchone()
            if not prod_row:
                raise ValidationError(f"Product '{product_id}' does not exist.", field="product_id")
            prod = Product.from_row(prod_row)

            final_vendor = (vendor_name or prod.supplier_name).strip()
            final_price = round(float(unit_price if unit_price is not None else prod.unit_price), 2)
            if final_price <= 0:
                raise ValidationError("PO unit price must be positive.", field="unit_price")

            cursor.execute(
                """
                INSERT INTO purchase_orders (
                    po_number, product_id, product_name, sku, vendor_name,
                    ordered_qty, unit_price, status, requested_by, expected_date,
                    vendor_notes, tracking_code, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, 'Sent to Vendor', ?, ?, ?, '', ?, ?)
                """,
                (
                    po_num,
                    prod.product_id,
                    prod.name,
                    prod.sku,
                    final_vendor,
                    int(ordered_qty),
                    final_price,
                    requested_by.strip() or "Procurement Officer",
                    expected_date.strip() or "2026-12-28",
                    notes.strip(),
                    now,
                    now,
                ),
            )
            po_id = cursor.lastrowid

            cursor.execute(
                """
                INSERT INTO audit_logs (entity_type, entity_id, action, old_values, new_values, reason, timestamp)
                VALUES ('PURCHASE_ORDER', ?, 'CREATE', NULL, ?, ?, ?)
                """,
                (
                    po_num,
                    json.dumps({"product_id": prod.product_id, "qty": int(ordered_qty), "vendor": final_vendor}),
                    f"PO raised by {requested_by}",
                    now,
                ),
            )

        return PurchaseOrder(
            id=po_id,
            po_number=po_num,
            product_id=prod.product_id,
            product_name=prod.name,
            sku=prod.sku,
            vendor_name=final_vendor,
            ordered_qty=int(ordered_qty),
            unit_price=final_price,
            status="Sent to Vendor",
            requested_by=requested_by,
            expected_date=expected_date,
            vendor_notes=notes.strip(),
            tracking_code="",
            created_at=now,
            updated_at=now,
        )

    def vendor_update_po_status(
        self,
        po_number: str,
        new_status: str,
        tracking_code: str = "",
        vendor_notes: str = "",
        actor: str = "Vendor Partner",
    ) -> PurchaseOrder:
        """Allows Vendor Partner (or Procurement) to accept or dispatch a PO with tracking info."""
        allowed = ("Sent to Vendor", "Vendor Accepted", "Vendor Dispatched", "Cancelled")
        if new_status not in allowed:
            raise ValidationError(f"Unsupported PO status '{new_status}'.", field="status")

        now = current_iso_time()
        with self.manager.transaction() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM purchase_orders WHERE po_number = ?", (po_number,))
            row = cursor.fetchone()
            if not row:
                raise ValidationError(f"Purchase Order '{po_number}' not found.", field="po_number")
            existing = PurchaseOrder.from_row(row)
            if existing.status == "GRN Completed":
                raise ValidationError("Cannot modify a PO after GRN Quality Inspection is completed.", field="status")

            final_tracking = tracking_code.strip() or existing.tracking_code or (f"TRK-{po_number[-3:]}-99" if new_status == "Vendor Dispatched" else "")
            final_notes = vendor_notes.strip() or existing.vendor_notes

            cursor.execute(
                """
                UPDATE purchase_orders
                SET status = ?, tracking_code = ?, vendor_notes = ?, updated_at = ?
                WHERE po_number = ?
                """,
                (new_status, final_tracking, final_notes, now, po_number),
            )

            cursor.execute(
                """
                INSERT INTO audit_logs (entity_type, entity_id, action, old_values, new_values, reason, timestamp)
                VALUES ('PURCHASE_ORDER', ?, 'UPDATE', ?, ?, ?, ?)
                """,
                (
                    po_number,
                    json.dumps({"status": existing.status}),
                    json.dumps({"status": new_status, "tracking_code": final_tracking}),
                    f"Vendor/PO update by {actor}",
                    now,
                ),
            )

            cursor.execute("SELECT * FROM purchase_orders WHERE po_number = ?", (po_number,))
            return PurchaseOrder.from_row(cursor.fetchone())


procurement_service = ProcurementService()
