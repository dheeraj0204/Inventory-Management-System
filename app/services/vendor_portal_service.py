"""Dedicated Vendor Partner Portal Service providing real-time sync with User Inventory items."""

import json
from typing import Any, Dict, List
from app.database.connection import DatabaseManager, db_manager
from app.database.schema import current_iso_time
from app.models.erp_models import PurchaseOrder
from app.models.product import Product
from app.utils.validators import ValidationError


class VendorPortalService:
    """Fetches live user-created inventory items, replenishment signals, PO queue, and vendor KPIs."""

    def __init__(self, manager: DatabaseManager = db_manager):
        self.manager = manager

    def get_vendor_dashboard_feed(self, vendor_filter: str = "", search_query: str = "") -> Dict[str, Any]:
        """Returns complete live user inventory feed, replenishment alerts, POs, and vendor quality KPIs."""
        with self.manager.get_connection() as conn:
            cursor = conn.cursor()

            # 1. Fetch ALL live inventory items managed by Users
            p_query = "SELECT * FROM products WHERE 1=1"
            p_params: List[Any] = []
            if vendor_filter and vendor_filter != "All":
                p_query += " AND LOWER(supplier_name) LIKE ?"
                p_params.append(f"%{vendor_filter.strip().lower()}%")
            if search_query and search_query.strip():
                pat = f"%{search_query.strip().lower()}%"
                p_query += " AND (LOWER(name) LIKE ? OR LOWER(sku) LIKE ? OR LOWER(product_id) LIKE ? OR LOWER(supplier_name) LIKE ?)"
                p_params.extend([pat, pat, pat, pat])
            p_query += " ORDER BY (quantity <= reorder_level) DESC, updated_at DESC"
            cursor.execute(p_query, p_params)
            products = [Product.from_row(r) for r in cursor.fetchall()]

            # Enrich each user item with replenishment signal & latest user audit timestamp
            enriched_items = []
            replenishment_opportunity_val = 0.0
            urgent_items_count = 0

            for p in products:
                d = p.to_dict()
                if p.quantity == 0:
                    urgency = "CRITICAL"
                    suggested_qty = max(10, p.reorder_level * 3)
                    urgent_items_count += 1
                elif p.quantity <= p.reorder_level:
                    urgency = "HIGH"
                    suggested_qty = max(5, (p.reorder_level * 2) - p.quantity)
                    urgent_items_count += 1
                elif p.quantity <= int(p.reorder_level * 1.5):
                    urgency = "WATCH"
                    suggested_qty = max(5, p.reorder_level)
                else:
                    urgency = "OPTIMAL"
                    suggested_qty = 0

                est_restock_value = round(suggested_qty * p.unit_price, 2)
                replenishment_opportunity_val += est_restock_value
                d["urgency"] = urgency
                d["suggested_restock_qty"] = suggested_qty
                d["estimated_restock_value"] = est_restock_value
                enriched_items.append(d)

            # 2. Distinct suppliers registered by Users
            cursor.execute("SELECT DISTINCT supplier_name FROM products ORDER BY supplier_name ASC")
            suppliers = [r["supplier_name"] for r in cursor.fetchall()]

            # 3. Purchase Orders synced between Users and Vendors
            cursor.execute("SELECT * FROM purchase_orders ORDER BY id DESC")
            pos = [PurchaseOrder.from_row(r).to_dict() for r in cursor.fetchall()]

            # 4. GRN Quality Inspection scorecard for Vendor deliveries
            cursor.execute(
                """
                SELECT
                    COUNT(*) AS total_grns,
                    COALESCE(SUM(received_qty), 0) AS total_received,
                    COALESCE(SUM(accepted_qty), 0) AS total_accepted,
                    COALESCE(SUM(rejected_qty), 0) AS total_rejected
                FROM grn_inspections
                """
            )
            grn_agg = cursor.fetchone()
            tot_rec = grn_agg["total_received"] or 0
            tot_acc = grn_agg["total_accepted"] or 0
            quality_pass_rate = 100.0 if tot_rec == 0 else round((tot_acc / tot_rec) * 100, 1)

            # 5. Latest User Catalog & Stock Activity Stream visible to Vendors
            cursor.execute(
                """
                SELECT entity_type, entity_id, action, reason, timestamp
                FROM audit_logs
                ORDER BY id DESC
                LIMIT 12
                """
            )
            live_activity = [dict(r) for r in cursor.fetchall()]

            open_pos = [po for po in pos if po["status"] in ("Sent to Vendor", "Vendor Accepted")]
            dispatched_pos = [po for po in pos if po["status"] == "Vendor Dispatched"]

            return {
                "kpis": {
                    "synced_user_items": len(enriched_items),
                    "total_user_units": sum(p.quantity for p in products),
                    "total_catalog_valuation": round(sum(p.total_valuation for p in products), 2),
                    "urgent_restock_items": urgent_items_count,
                    "replenishment_opportunity_value": round(replenishment_opportunity_val, 2),
                    "open_po_count": len(open_pos),
                    "dispatched_in_transit": len(dispatched_pos),
                    "grn_quality_pass_rate": quality_pass_rate,
                },
                "suppliers": suppliers,
                "inventory_items": enriched_items,
                "purchase_orders": pos,
                "live_user_activity": live_activity,
            }

    def submit_proactive_vendor_shipment(
        self,
        product_id: str,
        dispatch_qty: int,
        vendor_actor: str,
        tracking_code: str = "",
        vendor_notes: str = "",
    ) -> PurchaseOrder:
        """Allows a Vendor to proactively dispatch a restock shipment for a User inventory item."""
        qty = int(dispatch_qty)
        if qty <= 0:
            raise ValidationError("Dispatch quantity must be strictly positive.", field="dispatch_qty")

        now = current_iso_time()
        with self.manager.transaction() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM products WHERE product_id = ?", (product_id,))
            prod_row = cursor.fetchone()
            if not prod_row:
                raise ValidationError(f"Product '{product_id}' not found.", field="product_id")
            prod = Product.from_row(prod_row)

            cursor.execute("SELECT COUNT(*) AS cnt FROM purchase_orders")
            po_num = f"PO-VND-{201 + cursor.fetchone()['cnt']}"
            trk = tracking_code.strip() or f"TRK-VND-{po_num[-3:]}"
            note = vendor_notes.strip() or f"Proactive low-stock replenishment dispatched by {vendor_actor}"

            cursor.execute(
                """
                INSERT INTO purchase_orders (
                    po_number, product_id, product_name, sku, vendor_name,
                    ordered_qty, unit_price, status, requested_by, expected_date,
                    vendor_notes, tracking_code, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, 'Vendor Dispatched', ?, 'Immediate Transit', ?, ?, ?, ?)
                """,
                (
                    po_num, prod.product_id, prod.name, prod.sku, prod.supplier_name,
                    qty, prod.unit_price, f"Vendor Portal ({vendor_actor})",
                    note, trk, now, now,
                ),
            )
            po_id = cursor.lastrowid

            cursor.execute(
                """
                INSERT INTO audit_logs (entity_type, entity_id, action, old_values, new_values, reason, timestamp)
                VALUES ('VENDOR_SHIPMENT', ?, 'CREATE', NULL, ?, ?, ?)
                """,
                (
                    po_num,
                    json.dumps({"product_id": prod.product_id, "qty": qty, "tracking_code": trk}),
                    f"Vendor replenishment shipment by {vendor_actor}",
                    now,
                ),
            )

        return PurchaseOrder(
            id=po_id,
            po_number=po_num,
            product_id=prod.product_id,
            product_name=prod.name,
            sku=prod.sku,
            vendor_name=prod.supplier_name,
            ordered_qty=qty,
            unit_price=prod.unit_price,
            status="Vendor Dispatched",
            requested_by=f"Vendor Portal ({vendor_actor})",
            expected_date="Immediate Transit",
            vendor_notes=note,
            tracking_code=trk,
            created_at=now,
            updated_at=now,
        )


vendor_portal_service = VendorPortalService()
