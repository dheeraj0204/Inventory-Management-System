"""Warehouse Logistics, Dispatch, Stocktaking Reconciliation, and Quarantine Write-Off Service."""

import json
from typing import Any, Dict, List
from app.database.connection import DatabaseManager, db_manager
from app.database.schema import current_iso_time
from app.models.erp_models import DamagedStockLog, StocktakeAudit, WarehouseTransfer
from app.models.product import Product
from app.utils.validators import ValidationError


class WarehouseService:
    """Manages storage bin transfers, outbound dispatches, customer returns, cycle counts, and quarantine."""

    def __init__(self, manager: DatabaseManager = db_manager):
        self.manager = manager

    def list_transfers(self, transfer_type: str = "All", limit: int = 100) -> List[WarehouseTransfer]:
        """Lists warehouse transfers, dispatches, and returns."""
        query = "SELECT * FROM warehouse_transfers WHERE 1=1"
        params: List[Any] = []
        if transfer_type and transfer_type != "All":
            query += " AND transfer_type = ?"
            params.append(transfer_type)
        query += " ORDER BY id DESC LIMIT ?"
        params.append(limit)
        with self.manager.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(query, params)
            return [WarehouseTransfer.from_row(r) for r in cursor.fetchall()]

    def execute_transfer_or_dispatch(
        self,
        product_id: str,
        transfer_type: str,
        to_location: str,
        quantity: int,
        handled_by: str,
        from_location: str = "",
        reference_note: str = "",
    ) -> WarehouseTransfer:
        """Executes BIN_TRANSFER, SALES_DISPATCH, DEPT_ISSUE, or CUSTOMER_RETURN atomically."""
        allowed_types = ("BIN_TRANSFER", "SALES_DISPATCH", "DEPT_ISSUE", "CUSTOMER_RETURN")
        if transfer_type not in allowed_types:
            raise ValidationError(f"Invalid transfer_type '{transfer_type}'.", field="transfer_type")

        qty = int(quantity)
        if qty <= 0:
            raise ValidationError("Quantity must be greater than 0.", field="quantity")
        if not to_location or not to_location.strip():
            raise ValidationError("Destination location or customer/department is required.", field="to_location")

        now = current_iso_time()
        prefix_map = {
            "BIN_TRANSFER": "TRF",
            "SALES_DISPATCH": "SLS",
            "DEPT_ISSUE": "ISS",
            "CUSTOMER_RETURN": "RET",
        }

        with self.manager.transaction() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM products WHERE product_id = ?", (product_id,))
            prod_row = cursor.fetchone()
            if not prod_row:
                raise ValidationError(f"Product '{product_id}' not found.", field="product_id")
            prod = Product.from_row(prod_row)

            src_loc = (from_location or prod.storage_bin or "WH-A-01 (Main Electronics Bay)").strip()
            dst_loc = to_location.strip()

            if transfer_type in ("SALES_DISPATCH", "DEPT_ISSUE") and qty > prod.quantity:
                raise ValidationError(
                    f"Poka-Yoke Negative Stock Block: Cannot dispatch {qty} units (only {prod.quantity} available).",
                    field="quantity",
                )
            if transfer_type == "BIN_TRANSFER" and qty > prod.quantity:
                raise ValidationError(
                    f"Cannot transfer {qty} units when current stock is {prod.quantity}.",
                    field="quantity",
                )

            cursor.execute("SELECT COUNT(*) AS cnt FROM warehouse_transfers")
            code = f"{prefix_map[transfer_type]}-2026-{301 + cursor.fetchone()['cnt']}"

            cursor.execute(
                """
                INSERT INTO warehouse_transfers (
                    transfer_code, product_id, product_name, transfer_type,
                    from_location, to_location, quantity, handled_by, reference_note, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    code, prod.product_id, prod.name, transfer_type,
                    src_loc, dst_loc, qty, handled_by.strip() or "Warehouse Lead",
                    reference_note.strip(), now,
                ),
            )
            trf_id = cursor.lastrowid

            new_qty = prod.quantity
            new_bin = prod.storage_bin

            if transfer_type == "BIN_TRANSFER":
                new_bin = dst_loc
                cursor.execute(
                    "UPDATE products SET storage_bin = ?, updated_at = ? WHERE product_id = ?",
                    (new_bin, now, prod.product_id),
                )
            elif transfer_type in ("SALES_DISPATCH", "DEPT_ISSUE"):
                new_qty = prod.quantity - qty
                cursor.execute(
                    "UPDATE products SET quantity = ?, updated_at = ? WHERE product_id = ?",
                    (new_qty, now, prod.product_id),
                )
                cursor.execute(
                    """
                    INSERT INTO stock_movements (product_id, movement_type, quantity_change, previous_quantity, new_quantity, reason, timestamp)
                    VALUES (?, 'OUT', ?, ?, ?, ?, ?)
                    """,
                    (
                        prod.product_id, -qty, prod.quantity, new_qty,
                        f"{transfer_type} ({code}) -> {dst_loc}: {reference_note or 'Dispatched'}",
                        now,
                    ),
                )
            elif transfer_type == "CUSTOMER_RETURN":
                new_qty = prod.quantity + qty
                cursor.execute(
                    "UPDATE products SET quantity = ?, updated_at = ? WHERE product_id = ?",
                    (new_qty, now, prod.product_id),
                )
                cursor.execute(
                    """
                    INSERT INTO stock_movements (product_id, movement_type, quantity_change, previous_quantity, new_quantity, reason, timestamp)
                    VALUES (?, 'IN', ?, ?, ?, ?, ?)
                    """,
                    (
                        prod.product_id, qty, prod.quantity, new_qty,
                        f"Customer Return ({code}) from {src_loc}: {reference_note or 'Restocked'}",
                        now,
                    ),
                )

            cursor.execute(
                """
                INSERT INTO audit_logs (entity_type, entity_id, action, old_values, new_values, reason, timestamp)
                VALUES ('LOGISTICS', ?, 'STOCK_ADJUSTMENT', ?, ?, ?, ?)
                """,
                (
                    code,
                    json.dumps({"product_id": prod.product_id, "qty": prod.quantity, "bin": prod.storage_bin}),
                    json.dumps({"type": transfer_type, "new_qty": new_qty, "to": dst_loc}),
                    f"{transfer_type} handled by {handled_by}",
                    now,
                ),
            )

        return WarehouseTransfer(
            id=trf_id,
            transfer_code=code,
            product_id=prod.product_id,
            product_name=prod.name,
            transfer_type=transfer_type,
            from_location=src_loc,
            to_location=dst_loc,
            quantity=qty,
            handled_by=handled_by,
            reference_note=reference_note,
            created_at=now,
        )
