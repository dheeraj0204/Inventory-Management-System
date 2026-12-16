"""Item Master Catalog, Stock Adjustments, Valuation Summary, and Audit Log Blueprint."""

from flask import Blueprint, jsonify, request
from app.api.auth_routes import current_session_actor
from app.services import audit_service, inventory_service, procurement_service, product_service
from app.utils.logger import logger
from app.utils.validators import ValidationError

catalog_bp = Blueprint("catalog_bp", __name__)


@catalog_bp.route("/api/products", methods=["GET"])
def list_products():
    category = request.args.get("category", "").strip() or "All"
    storage_bin = request.args.get("storage_bin", "").strip()
    search_query = request.args.get("search", "").strip()
    low_stock = request.args.get("low_stock", "").lower() in ("true", "1", "yes")

    products = product_service.get_all_products(
        search_query=search_query,
        category_filter=category,
    )
    if storage_bin and storage_bin != "All":
        products = [p for p in products if p.storage_bin == storage_bin]
    if low_stock:
        products = [p for p in products if p.is_low_stock]

    return jsonify({
        "success": True,
        "count": len(products),
        "products": [p.to_dict() for p in products],
    })


@catalog_bp.route("/api/products/next-id", methods=["GET"])
def next_product_id():
    return jsonify({"success": True, "next_id": product_service.generate_next_product_id()})


@catalog_bp.route("/api/products/<product_id>", methods=["GET"])
def get_product(product_id: str):
    product = product_service.get_product_by_id(product_id)
    if not product:
        return jsonify({"success": False, "message": f"Product '{product_id}' not found."}), 404

    movements = inventory_service.get_stock_movements(product_id=product_id, limit=25)
    pos = [po.to_dict() for po in procurement_service.list_purchase_orders() if po.product_id == product_id]
    return jsonify({
        "success": True,
        "product": product.to_dict(),
        "movements": movements,
        "purchase_orders": pos,
    })


@catalog_bp.route("/api/products", methods=["POST"])
def create_product():
    data = request.get_json(silent=True) or {}
    actor = current_session_actor()
    reason = data.pop("change_reason", f"Registered by {actor}")
    try:
        new_prod = product_service.create_product(data, change_reason=reason)
        return jsonify({
            "success": True,
            "message": f"Product '{new_prod.name}' ({new_prod.product_id}) registered & synced to Vendor Portal.",
            "product": new_prod.to_dict(),
        }), 201
    except ValidationError as e:
        return jsonify({"success": False, "message": str(e), "field": e.field}), 400
    except Exception as e:
        logger.error(f"Error creating product: {e}", exc_info=True)
        return jsonify({"success": False, "message": str(e)}), 500


@catalog_bp.route("/api/products/<product_id>", methods=["PUT"])
def update_product(product_id: str):
    data = request.get_json(silent=True) or {}
    actor = current_session_actor()
    reason = data.pop("change_reason", f"Updated by {actor}")
    try:
        if "quantity" not in data or data["quantity"] is None:
            existing = product_service.get_product_by_id(product_id)
            if existing:
                data["quantity"] = existing.quantity

        updated_prod = product_service.update_product(product_id, data, change_reason=reason)
        return jsonify({
            "success": True,
            "message": f"Product '{updated_prod.product_id}' updated & synced live.",
            "product": updated_prod.to_dict(),
        })
    except ValidationError as e:
        return jsonify({"success": False, "message": str(e), "field": e.field}), 400
    except Exception as e:
        logger.error(f"Error updating product: {e}", exc_info=True)
        return jsonify({"success": False, "message": str(e)}), 500


@catalog_bp.route("/api/products/<product_id>", methods=["DELETE"])
def delete_product(product_id: str):
    payload = request.get_json(silent=True) or {}
    actor = current_session_actor()
    reason = payload.get("reason", f"Decommissioned by {actor}")
    try:
        deleted = product_service.delete_product(product_id, reason=reason)
        if not deleted:
            return jsonify({"success": False, "message": f"Product '{product_id}' not found."}), 404
        return jsonify({"success": True, "message": f"Product '{product_id}' deleted with audit log."})
    except ValidationError as e:
        return jsonify({"success": False, "message": str(e), "field": e.field}), 400
    except Exception as e:
        logger.error(f"Error deleting product: {e}", exc_info=True)
        return jsonify({"success": False, "message": str(e)}), 500


@catalog_bp.route("/api/inventory/adjust", methods=["POST"])
def adjust_stock():
    payload = request.get_json(silent=True) or {}
    product_id = str(payload.get("product_id", "")).strip()
    new_quantity = payload.get("new_quantity")
    reason = str(payload.get("reason", "")).strip()

    if not product_id:
        return jsonify({"success": False, "message": "Product ID is required."}), 400
    if new_quantity is None:
        return jsonify({"success": False, "message": "New quantity is required."}), 400
    if not reason:
        return jsonify({"success": False, "message": "Adjustment reason is mandatory for audit trail."}), 400

    try:
        movement = inventory_service.adjust_stock(
            product_id=product_id,
            new_quantity=int(new_quantity),
            reason=f"{reason} [{current_session_actor()}]",
        )
        prod = product_service.get_product_by_id(product_id)
        return jsonify({
            "success": True,
            "message": f"Stock adjusted for {product_id} ({movement.movement_type} {abs(movement.quantity_change)} units).",
            "movement": movement.to_dict(),
            "product": prod.to_dict() if prod else None,
        })
    except ValidationError as e:
        return jsonify({"success": False, "message": str(e), "field": e.field}), 400
    except Exception as e:
        logger.error(f"Error adjusting stock: {e}", exc_info=True)
        return jsonify({"success": False, "message": str(e)}), 500


@catalog_bp.route("/api/inventory/summary", methods=["GET"])
def inventory_summary():
    summary = inventory_service.get_inventory_summary()
    products = product_service.get_all_products()
    low_stock_items = [p.to_dict() for p in products if p.is_low_stock]
    pos = procurement_service.list_purchase_orders()
    active_pos = [p for p in pos if p.status not in ("GRN Completed", "Cancelled")]
    active_po_value = round(sum(p.total_amount for p in active_pos), 2)

    # Bin distribution
    bin_map = {}
    for p in products:
        b = p.storage_bin
        entry = bin_map.setdefault(b, {"storage_bin": b, "sku_count": 0, "total_units": 0, "valuation": 0.0})
        entry["sku_count"] += 1
        entry["total_units"] += p.quantity
        entry["valuation"] = round(entry["valuation"] + p.total_valuation, 2)

    return jsonify({
        "success": True,
        "total_valuation": summary["total_valuation"],
        "total_units": summary["total_units"],
        "total_items": summary["total_products"],
        "low_stock_count": summary["low_stock_count"],
        "active_po_count": len(active_pos),
        "active_po_value": active_po_value,
        "low_stock_items": low_stock_items,
        "category_breakdown": summary["category_breakdown"],
        "bin_breakdown": list(bin_map.values()),
        "recent_activities": summary["recent_activities"],
    })


@catalog_bp.route("/api/inventory/movements", methods=["GET"])
def list_movements():
    product_id = request.args.get("product_id", "").strip() or None
    limit = int(request.args.get("limit", 100))
    movements = inventory_service.get_stock_movements(product_id=product_id, limit=limit)
    return jsonify({
        "success": True,
        "count": len(movements),
        "movements": movements,
    })


@catalog_bp.route("/api/audit/logs", methods=["GET"])
def list_audit_logs():
    search_query = request.args.get("search", "").strip()
    action_filter = request.args.get("action", "All").strip()
    entity_id = request.args.get("entity_id", "").strip() or None
    limit = int(request.args.get("limit", 150))

    logs = audit_service.get_audit_logs(
        search_query=search_query,
        action_filter=action_filter,
        entity_id=entity_id,
        limit=limit,
    )
    return jsonify({
        "success": True,
        "count": len(logs),
        "logs": [l.to_dict() for l in logs],
    })


@catalog_bp.route("/api/exports/csv/inventory", methods=["GET"])
def export_inventory_csv():
    """Exports live SQLite Item Master & stock valuation ledger as a downloadable CSV."""
    import csv
    import io
    from flask import Response

    products = product_service.get_all_products()
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow([
        "Product ID", "Product Name", "Category", "SKU", "Warehouse Bin",
        "Quantity", "Reorder Level", "Unit Price (INR)", "Total Valuation (INR)",
        "Low Stock Alert", "Supplier Name", "Updated At",
    ])
    for p in products:
        writer.writerow([
            p.product_id, p.name, p.category, p.sku, p.storage_bin,
            p.quantity, p.reorder_level, f"{p.unit_price:.2f}", f"{p.total_valuation:.2f}",
            "YES" if p.is_low_stock else "NO", p.supplier_name, p.updated_at,
        ])

    return Response(
        buf.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment; filename=Live_Inventory_Catalog.csv"},
    )
