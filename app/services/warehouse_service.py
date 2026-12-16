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

    def list_stocktakes(self, limit: int = 100) -> List[StocktakeAudit]:
        """Lists physical stocktaking cycle counts and variance reconciliations."""
        with self.manager.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM stocktake_audits ORDER BY id DESC LIMIT ?", (limit,))
            return [StocktakeAudit.from_row(r) for r in cursor.fetchall()]

    def record_stocktake_reconciliation(
        self,
        product_id: str,
        physical_qty: int,
        auditor: str,
        auto_reconcile: bool = True,
        notes: str = "",
    ) -> StocktakeAudit:
        """Compares physical count vs SQLite system stock and optionally reconciles variance atomically."""
        phys = int(physical_qty)
        if phys < 0:
            raise ValidationError("Physical count cannot be negative.", field="physical_qty")

        now = current_iso_time()
        with self.manager.transaction() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM products WHERE product_id = ?", (product_id,))
            prod_row = cursor.fetchone()
            if not prod_row:
                raise ValidationError(f"Product '{product_id}' not found.", field="product_id")
            prod = Product.from_row(prod_row)

            variance = phys - prod.quantity
            cursor.execute("SELECT COUNT(*) AS cnt FROM stocktake_audits")
            code = f"STK-2026-{701 + cursor.fetchone()['cnt']}"

            cursor.execute(
                """
                INSERT INTO stocktake_audits (
                    audit_code, product_id, product_name, system_qty, physical_qty,
                    variance, reconciled, auditor, notes, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    code, prod.product_id, prod.name, prod.quantity, phys,
                    variance, 1 if auto_reconcile else 0,
                    auditor.strip() or "Stock Auditor", notes.strip(), now,
                ),
            )
            stk_id = cursor.lastrowid

            if auto_reconcile and variance != 0:
                cursor.execute(
                    "UPDATE products SET quantity = ?, updated_at = ? WHERE product_id = ?",
                    (phys, now, prod.product_id),
                )
                m_type = "IN" if variance > 0 else "OUT"
                cursor.execute(
                    """
                    INSERT INTO stock_movements (product_id, movement_type, quantity_change, previous_quantity, new_quantity, reason, timestamp)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        prod.product_id, m_type, variance, prod.quantity, phys,
                        f"Physical Stocktake Reconciliation ({code}) by {auditor}: {notes or 'Cycle count adjustment'}",
                        now,
                    ),
                )

            cursor.execute(
                """
                INSERT INTO audit_logs (entity_type, entity_id, action, old_values, new_values, reason, timestamp)
                VALUES ('STOCKTAKE', ?, 'STOCK_ADJUSTMENT', ?, ?, ?, ?)
                """,
                (
                    code,
                    json.dumps({"product_id": prod.product_id, "system_qty": prod.quantity}),
                    json.dumps({"physical_qty": phys, "variance": variance, "reconciled": auto_reconcile}),
                    f"Stocktake audit by {auditor}",
                    now,
                ),
            )

        return StocktakeAudit(
            id=stk_id,
            audit_code=code,
            product_id=prod.product_id,
            product_name=prod.name,
            system_qty=prod.quantity,
            physical_qty=phys,
            variance=variance,
            reconciled=auto_reconcile,
            auditor=auditor,
            notes=notes,
            created_at=now,
        )

    def list_damaged_logs(self, limit: int = 100) -> List[DamagedStockLog]:
        """Lists damaged, expired, obsolete, and GRN-rejected quarantine logs."""
        with self.manager.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM damaged_stock_logs ORDER BY id DESC LIMIT ?", (limit,))
            return [DamagedStockLog.from_row(r) for r in cursor.fetchall()]

    def record_damaged_or_expired_stock(
        self,
        product_id: str,
        issue_type: str,
        quantity: int,
        disposition: str,
        reported_by: str,
        reason: str = "",
    ) -> DamagedStockLog:
        """Quarantines/writes off damaged, expired, or obsolete stock from active inventory."""
        qty = int(quantity)
        if qty <= 0:
            raise ValidationError("Quarantine quantity must be greater than 0.", field="quantity")
        allowed_issues = ("Damaged", "Expired", "Obsolete", "GRN_Rejected")
        if issue_type not in allowed_issues:
            issue_type = "Damaged"

        now = current_iso_time()
        with self.manager.transaction() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM products WHERE product_id = ?", (product_id,))
            prod_row = cursor.fetchone()
            if not prod_row:
                raise ValidationError(f"Product '{product_id}' not found.", field="product_id")
            prod = Product.from_row(prod_row)

            if qty > prod.quantity:
                raise ValidationError(
                    f"Cannot quarantine {qty} units (active stock is {prod.quantity}).",
                    field="quantity",
                )

            new_qty = prod.quantity - qty
            loss = round(qty * prod.unit_price, 2)
            cursor.execute("SELECT COUNT(*) AS cnt FROM damaged_stock_logs")
            code = f"QRN-2026-{901 + cursor.fetchone()['cnt']}"

            cursor.execute(
                """
                INSERT INTO damaged_stock_logs (
                    record_code, product_id, product_name, issue_type, quantity,
                    financial_loss, disposition, reported_by, reason, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    code, prod.product_id, prod.name, issue_type, qty,
                    loss, disposition.strip() or "Quarantined",
                    reported_by.strip() or "Warehouse Supervisor", reason.strip(), now,
                ),
            )
            rec_id = cursor.lastrowid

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
                    f"{issue_type} Write-Off/Quarantine ({code}): {reason or disposition}",
                    now,
                ),
            )
            cursor.execute(
                """
                INSERT INTO audit_logs (entity_type, entity_id, action, old_values, new_values, reason, timestamp)
                VALUES ('QUARANTINE', ?, 'STOCK_ADJUSTMENT', ?, ?, ?, ?)
                """,
                (
                    code,
                    json.dumps({"product_id": prod.product_id, "qty": prod.quantity}),
                    json.dumps({"new_qty": new_qty, "issue_type": issue_type, "loss": loss}),
                    f"{issue_type} stock quarantined by {reported_by}",
                    now,
                ),
            )

        return DamagedStockLog(
            id=rec_id,
            record_code=code,
            product_id=prod.product_id,
            product_name=prod.name,
            issue_type=issue_type,
            quantity=qty,
            financial_loss=loss,
            disposition=disposition,
            reported_by=reported_by,
            reason=reason,
            created_at=now,
        )


warehouse_service = WarehouseService()
