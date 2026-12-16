"""ERP Workflows Blueprint: Purchase Orders, GRN Quality Gate, Transfers, Dispatch, Stocktaking & Quarantine."""

from flask import Blueprint, jsonify, request
from app.api.auth_routes import current_session_actor
from app.services import grn_service, procurement_service, warehouse_service
from app.utils.validators import ValidationError

erp_bp = Blueprint("erp_bp", __name__)


@erp_bp.route("/api/erp/purchase-orders", methods=["GET", "POST"])
def handle_purchase_orders():
    if request.method == "POST":
        payload = request.get_json(silent=True) or {}
        try:
            po = procurement_service.create_purchase_order(
                product_id=str(payload.get("product_id", "")).strip(),
                ordered_qty=int(payload.get("ordered_qty", 0)),
                requested_by=current_session_actor(),
                expected_date=str(payload.get("expected_date", "2026-12-28")).strip(),
                vendor_name=payload.get("vendor_name"),
                unit_price=payload.get("unit_price"),
                notes=str(payload.get("notes", "")).strip(),
            )
            return jsonify({
                "success": True,
                "message": f"Purchase Order {po.po_number} transmitted live to Vendor Portal.",
                "purchase_order": po.to_dict(),
            }), 201
        except ValidationError as e:
            return jsonify({"success": False, "message": str(e), "field": e.field}), 400

    status_filter = request.args.get("status", "All").strip()
    vendor_filter = request.args.get("vendor", "").strip()
    pos = procurement_service.list_purchase_orders(status_filter=status_filter, vendor_filter=vendor_filter)
    return jsonify({"success": True, "count": len(pos), "purchase_orders": [p.to_dict() for p in pos]})


@erp_bp.route("/api/erp/purchase-orders/<po_number>/status", methods=["POST"])
def update_po_status(po_number: str):
    payload = request.get_json(silent=True) or {}
    try:
        po = procurement_service.vendor_update_po_status(
            po_number=po_number,
            new_status=str(payload.get("status", "")).strip(),
            tracking_code=str(payload.get("tracking_code", "")).strip(),
            vendor_notes=str(payload.get("vendor_notes", "")).strip(),
            actor=current_session_actor(),
        )
        return jsonify({
            "success": True,
            "message": f"PO {po.po_number} updated to '{po.status}'.",
            "purchase_order": po.to_dict(),
        })
    except ValidationError as e:
        return jsonify({"success": False, "message": str(e), "field": e.field}), 400


@erp_bp.route("/api/erp/grn", methods=["GET", "POST"])
def handle_grn():
    if request.method == "POST":
        payload = request.get_json(silent=True) or {}
        try:
            grn = grn_service.record_grn_inspection(
                product_id=str(payload.get("product_id", "")).strip(),
                received_qty=int(payload.get("received_qty", 0)),
                accepted_qty=int(payload.get("accepted_qty", 0)),
                rejected_qty=int(payload.get("rejected_qty", 0)),
                storage_bin=str(payload.get("storage_bin", "")).strip(),
                inspector=current_session_actor(),
                po_number=str(payload.get("po_number", "")).strip(),
                vendor_name=str(payload.get("vendor_name", "")).strip(),
                remarks=str(payload.get("remarks", "")).strip(),
            )
            return jsonify({
                "success": True,
                "message": f"{grn.grn_number} processed: +{grn.accepted_qty} units added to stock; {grn.rejected_qty} quarantined.",
                "grn": grn.to_dict(),
            }), 201
        except ValidationError as e:
            return jsonify({"success": False, "message": str(e), "field": e.field}), 400

    grns = grn_service.list_grns()
    return jsonify({"success": True, "count": len(grns), "grns": [g.to_dict() for g in grns]})


@erp_bp.route("/api/erp/transfers", methods=["GET", "POST"])
def handle_transfers():
    if request.method == "POST":
        payload = request.get_json(silent=True) or {}
        try:
            trf = warehouse_service.execute_transfer_or_dispatch(
                product_id=str(payload.get("product_id", "")).strip(),
                transfer_type=str(payload.get("transfer_type", "BIN_TRANSFER")).strip(),
                to_location=str(payload.get("to_location", "")).strip(),
                quantity=int(payload.get("quantity", 0)),
                handled_by=current_session_actor(),
                from_location=str(payload.get("from_location", "")).strip(),
                reference_note=str(payload.get("reference_note", "")).strip(),
            )
            return jsonify({
                "success": True,
                "message": f"Logistics transaction {trf.transfer_code} ({trf.transfer_type}) completed.",
                "transfer": trf.to_dict(),
            }), 201
        except ValidationError as e:
            return jsonify({"success": False, "message": str(e), "field": e.field}), 400

    ttype = request.args.get("type", "All").strip()
    trfs = warehouse_service.list_transfers(transfer_type=ttype)
    return jsonify({"success": True, "count": len(trfs), "transfers": [t.to_dict() for t in trfs]})


@erp_bp.route("/api/erp/stocktakes", methods=["GET", "POST"])
def handle_stocktakes():
    if request.method == "POST":
        payload = request.get_json(silent=True) or {}
        try:
            stk = warehouse_service.record_stocktake_reconciliation(
                product_id=str(payload.get("product_id", "")).strip(),
                physical_qty=int(payload.get("physical_qty", 0)),
                auditor=current_session_actor(),
                auto_reconcile=bool(payload.get("auto_reconcile", True)),
                notes=str(payload.get("notes", "")).strip(),
            )
            return jsonify({
                "success": True,
                "message": f"Stocktake {stk.audit_code} recorded (Variance: {stk.variance:+d} units).",
                "stocktake": stk.to_dict(),
            }), 201
        except ValidationError as e:
            return jsonify({"success": False, "message": str(e), "field": e.field}), 400

    stks = warehouse_service.list_stocktakes()
    return jsonify({"success": True, "count": len(stks), "stocktakes": [s.to_dict() for s in stks]})


@erp_bp.route("/api/erp/quarantine", methods=["GET", "POST"])
def handle_quarantine():
    if request.method == "POST":
        payload = request.get_json(silent=True) or {}
        try:
            q = warehouse_service.record_damaged_or_expired_stock(
                product_id=str(payload.get("product_id", "")).strip(),
                issue_type=str(payload.get("issue_type", "Damaged")).strip(),
                quantity=int(payload.get("quantity", 0)),
                disposition=str(payload.get("disposition", "Quarantined")).strip(),
                reported_by=current_session_actor(),
                reason=str(payload.get("reason", "")).strip(),
            )
            return jsonify({
                "success": True,
                "message": f"{q.record_code}: {q.quantity} units moved to quarantine (Loss: ₹{q.financial_loss:,.2f}).",
                "quarantine": q.to_dict(),
            }), 201
        except ValidationError as e:
            return jsonify({"success": False, "message": str(e), "field": e.field}), 400

    logs = warehouse_service.list_damaged_logs()
    total_loss = round(sum(l.financial_loss for l in logs), 2)
    return jsonify({
        "success": True,
        "count": len(logs),
        "total_financial_loss": total_loss,
        "quarantine_logs": [l.to_dict() for l in logs],
    })
