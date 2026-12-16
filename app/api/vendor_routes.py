"""Dedicated External Vendor Partner Portal Blueprint syncing live User Inventory items & POs."""

from flask import Blueprint, jsonify, request
from app.api.auth_routes import current_session_actor
from app.services import procurement_service, vendor_portal_service
from app.utils.validators import ValidationError

vendor_bp = Blueprint("vendor_bp", __name__)


@vendor_bp.route("/api/vendor/feed", methods=["GET"])
def vendor_live_feed():
    """Fetches real-time User inventory catalog, replenishment alerts, POs, and Vendor quality KPIs."""
    supplier = request.args.get("supplier", "All").strip()
    search = request.args.get("search", "").strip()
    feed = vendor_portal_service.get_vendor_dashboard_feed(vendor_filter=supplier, search_query=search)
    return jsonify({"success": True, **feed})


@vendor_bp.route("/api/vendor/po/<po_number>/respond", methods=["POST"])
def vendor_respond_po(po_number: str):
    """Allows Vendor Partner to Accept or Dispatch an incoming User Purchase Order."""
    payload = request.get_json(silent=True) or {}
    try:
        po = procurement_service.vendor_update_po_status(
            po_number=po_number,
            new_status=str(payload.get("status", "Vendor Dispatched")).strip(),
            tracking_code=str(payload.get("tracking_code", "")).strip(),
            vendor_notes=str(payload.get("vendor_notes", "")).strip(),
            actor=current_session_actor(),
        )
        return jsonify({
            "success": True,
            "message": f"PO {po.po_number} updated to '{po.status}' and synced to User GRN Queue!",
            "purchase_order": po.to_dict(),
        })
    except ValidationError as e:
        return jsonify({"success": False, "message": str(e), "field": e.field}), 400


@vendor_bp.route("/api/vendor/proactive-shipment", methods=["POST"])
def vendor_proactive_shipment():
    """Allows Vendor Partner to proactively dispatch replenishment stock for any User inventory item."""
    payload = request.get_json(silent=True) or {}
    try:
        po = vendor_portal_service.submit_proactive_vendor_shipment(
            product_id=str(payload.get("product_id", "")).strip(),
            dispatch_qty=int(payload.get("dispatch_qty", 0)),
            vendor_actor=current_session_actor(),
            tracking_code=str(payload.get("tracking_code", "")).strip(),
            vendor_notes=str(payload.get("vendor_notes", "")).strip(),
        )
        return jsonify({
            "success": True,
            "message": f"Replenishment shipment {po.po_number} dispatched to User GRN Quality Gate!",
            "purchase_order": po.to_dict(),
        }), 201
    except ValidationError as e:
        return jsonify({"success": False, "message": str(e), "field": e.field}), 400
