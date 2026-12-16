"""Goods Receipt Note (GRN) & Quality Inspection Gate Service with TQM Poka-Yoke enforcement."""

import json
from typing import Any, Dict, List, Optional
from app.database.connection import DatabaseManager, db_manager
from app.database.schema import current_iso_time
from app.models.erp_models import GRNInspection
from app.models.product import Product
from app.utils.validators import ValidationError


class GRNService:
    """Enforces incoming quality gate: only accepted units enter stock; rejected units route to quarantine & defect logs."""

    def __init__(self, manager: DatabaseManager = db_manager):
        self.manager = manager

    def list_grns(self, limit: int = 100) -> List[GRNInspection]:
        """Lists all GRN quality inspection records sorted newest first."""
        with self.manager.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM grn_inspections ORDER BY id DESC LIMIT ?", (limit,))
            return [GRNInspection.from_row(r) for r in cursor.fetchall()]

    def record_grn_inspection(
        self,
        product_id: str,
        received_qty: int,
        accepted_qty: int,
        rejected_qty: int,
        storage_bin: str,
        inspector: str,
        po_number: str = "",
        vendor_name: str = "",
        remarks: str = "",
    ) -> GRNInspection:
        """Executes transactional GRN Quality Gate with strict Poka-Yoke quantity balance check."""
        rec_q = int(received_qty)
        acc_q = int(accepted_qty)
        rej_q = int(rejected_qty)

        if rec_q <= 0:
            raise ValidationError("Received quantity must be greater than 0.", field="received_qty")
        if acc_q < 0 or rej_q < 0:
            raise ValidationError("Accepted and rejected quantities cannot be negative.", field="accepted_qty")
        if acc_q + rej_q != rec_q:
            raise ValidationError(
                f"Poka-Yoke Gate Error: Accepted ({acc_q}) + Rejected ({rej_q}) must equal Received ({rec_q}).",
                field="accepted_qty",
            )

        if rej_q == 0:
            q_status = "Passed"
        elif acc_q == 0:
            q_status = "Rejected"
        else:
            q_status = "Partial Reject"

        now = current_iso_time()

        with self.manager.transaction() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM products WHERE product_id = ?", (product_id,))
            prod_row = cursor.fetchone()
            if not prod_row:
                raise ValidationError(f"Product '{product_id}' not found.", field="product_id")
            prod = Product.from_row(prod_row)

            cursor.execute("SELECT COUNT(*) AS cnt FROM grn_inspections")
            grn_num = f"GRN-2026-{501 + cursor.fetchone()['cnt']}"
            final_vendor = (vendor_name or prod.supplier_name).strip()
            final_bin = (storage_bin or prod.storage_bin or "WH-A-01 (Main Electronics Bay)").strip()

            cursor.execute(
                """
                INSERT INTO grn_inspections (
                    grn_number, po_number, product_id, product_name, vendor_name,
                    received_qty, accepted_qty, rejected_qty, quality_status,
                    storage_bin, inspector, remarks, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    grn_num,
                    po_number.strip(),
                    prod.product_id,
                    prod.name,
                    final_vendor,
                    rec_q,
                    acc_q,
                    rej_q,
                    q_status,
                    final_bin,
                    inspector.strip() or "Quality Inspector",
                    remarks.strip(),
                    now,
                ),
            )
            grn_id = cursor.lastrowid

            # 1. Add ONLY accepted_qty to active product inventory & update storage_bin
            if acc_q > 0:
                new_qty = prod.quantity + acc_q
                cursor.execute(
                    "UPDATE products SET quantity = ?, storage_bin = ?, updated_at = ? WHERE product_id = ?",
                    (new_qty, final_bin, now, prod.product_id),
                )
                cursor.execute(
                    """
                    INSERT INTO stock_movements (product_id, movement_type, quantity_change, previous_quantity, new_quantity, reason, timestamp)
                    VALUES (?, 'IN', ?, ?, ?, ?, ?)
                    """,
                    (
                        prod.product_id,
                        acc_q,
                        prod.quantity,
                        new_qty,
                        f"GRN Cleared ({grn_num}) by {inspector}" + (f" [PO: {po_number}]" if po_number else ""),
                        now,
                    ),
                )

            # 2. Route rejected_qty automatically to Quarantine Log + TQM Defect Checksheet
            if rej_q > 0:
                cursor.execute("SELECT COUNT(*) AS cnt FROM damaged_stock_logs")
                qrn_code = f"QRN-2026-{901 + cursor.fetchone()['cnt']}"
                loss = round(rej_q * prod.unit_price, 2)
                cursor.execute(
                    """
                    INSERT INTO damaged_stock_logs (
                        record_code, product_id, product_name, issue_type, quantity,
                        financial_loss, disposition, reported_by, reason, created_at
                    ) VALUES (?, ?, ?, 'GRN_Rejected', ?, ?, 'Return to Vendor', ?, ?, ?)
                    """,
                    (
                        qrn_code,
                        prod.product_id,
                        prod.name,
                        rej_q,
                        loss,
                        inspector.strip() or "Quality Inspector",
                        f"Rejected during {grn_num}: {remarks or 'Failed incoming quality spec'}",
                        now,
                    ),
                )

                cursor.execute("SELECT COUNT(*) AS cnt FROM defects")
                def_code = f"DEF-{1001 + cursor.fetchone()['cnt']}"
                cursor.execute(
                    """
                    INSERT INTO defects (defect_code, category, description, severity, occurrence_count, status, corrective_action, created_at)
                    VALUES (?, 'Stock Mismatch', ?, 'High', ?, 'Open', 'Quarantined at GRN gate before entering inventory', ?)
                    """,
                    (
                        def_code,
                        f"{grn_num} rejected {rej_q} units of {prod.name} from {final_vendor}: {remarks or 'Non-conforming batch'}",
                        rej_q,
                        now,
                    ),
                )

            # 3. Complete linked Purchase Order if provided
            if po_number.strip():
                cursor.execute(
                    "UPDATE purchase_orders SET status = 'GRN Completed', updated_at = ? WHERE po_number = ?",
                    (now, po_number.strip()),
                )

            # 4. Immutable Audit Log
            cursor.execute(
                """
                INSERT INTO audit_logs (entity_type, entity_id, action, old_values, new_values, reason, timestamp)
                VALUES ('GRN', ?, 'STOCK_ADJUSTMENT', ?, ?, ?, ?)
                """,
                (
                    grn_num,
                    json.dumps({"product_id": prod.product_id, "previous_qty": prod.quantity}),
                    json.dumps({"accepted_qty": acc_q, "rejected_qty": rej_q, "quality_status": q_status}),
                    f"GRN Quality Inspection by {inspector}",
                    now,
                ),
            )

        return GRNInspection(
            id=grn_id,
            grn_number=grn_num,
            po_number=po_number.strip(),
            product_id=prod.product_id,
            product_name=prod.name,
            vendor_name=final_vendor,
            received_qty=rec_q,
            accepted_qty=acc_q,
            rejected_qty=rej_q,
            quality_status=q_status,
            storage_bin=final_bin,
            inspector=inspector,
            remarks=remarks,
            created_at=now,
        )


grn_service = GRNService()
