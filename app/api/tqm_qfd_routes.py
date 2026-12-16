"""TQM Analytics, 10-Role Stakeholder VoC, House of Quality (QFD), and Excel Export Blueprint."""

import tempfile
from pathlib import Path
from flask import Blueprint, jsonify, request, send_file
from app.config import PROJECT_ROOT
from app.services import qfd_service, tqm_service
from app.services.excel_export_service import (
    generate_house_of_quality_workbook,
    generate_stakeholder_voc_workbook,
)
from app.utils.validators import ValidationError

tqm_qfd_bp = Blueprint("tqm_qfd_bp", __name__)


@tqm_qfd_bp.route("/api/tqm/summary", methods=["GET"])
def tqm_summary():
    ctq = tqm_service.calculate_ctq_metrics()
    metrics = ctq.get("metrics", [])
    pass_count = sum(1 for m in metrics if m.get("status") == "PASS")
    overall_score = round((pass_count / len(metrics)) * 100, 1) if metrics else 100.0
    ctq["overall_compliance_score"] = overall_score
    ctq["indicators"] = metrics
    pareto_data = tqm_service.calculate_pareto_data()
    return jsonify({
        "success": True,
        "ctq_metrics": ctq,
        "pareto": pareto_data,
    })


@tqm_qfd_bp.route("/api/tqm/defects", methods=["GET", "POST"])
def tqm_defects():
    if request.method == "POST":
        payload = request.get_json(silent=True) or {}
        try:
            defect = tqm_service.add_defect(
                category=str(payload.get("category", "")).strip(),
                description=str(payload.get("description", "")).strip(),
                severity=str(payload.get("severity", "Medium")).strip(),
                occurrence_count=int(payload.get("occurrence_count", 1)),
                corrective_action=str(payload.get("corrective_action", "")).strip(),
            )
            return jsonify({"success": True, "defect": defect.to_dict()}), 201
        except ValidationError as e:
            return jsonify({"success": False, "message": str(e), "field": e.field}), 400

    status_filter = request.args.get("status", "All").strip()
    defects = tqm_service.get_all_defects(status_filter=status_filter)
    return jsonify({"success": True, "defects": [d.to_dict() for d in defects]})


@tqm_qfd_bp.route("/api/tqm/defects/<defect_code>/resolve", methods=["POST"])
def resolve_defect(defect_code: str):
    payload = request.get_json(silent=True) or {}
    action = str(payload.get("corrective_action", "Poka-Yoke control verified and closed")).strip()
    ok = tqm_service.resolve_defect(defect_code=defect_code, corrective_action=action)
    if not ok:
        return jsonify({"success": False, "message": f"Defect '{defect_code}' not found."}), 404
    return jsonify({"success": True, "message": f"Defect {defect_code} marked Resolved."})


@tqm_qfd_bp.route("/api/tqm/fmea", methods=["GET"])
def tqm_fmea():
    items = tqm_service.get_all_fmea()
    return jsonify({"success": True, "items": [item.to_dict() for item in items]})


@tqm_qfd_bp.route("/api/tqm/pdca", methods=["GET"])
def tqm_pdca():
    items = tqm_service.get_all_pdca()
    return jsonify({"success": True, "items": [item.to_dict() for item in items]})


@tqm_qfd_bp.route("/api/tqm/sipoc", methods=["GET"])
def tqm_sipoc():
    return jsonify({"success": True, "sipoc": tqm_service.get_sipoc_data()})


@tqm_qfd_bp.route("/api/tqm/fishbone", methods=["GET"])
def tqm_fishbone():
    return jsonify({"success": True, "fishbone": tqm_service.get_fishbone_data()})


@tqm_qfd_bp.route("/api/qfd/stakeholders-voc", methods=["GET"])
def qfd_stakeholders_voc():
    return jsonify({"success": True, **qfd_service.get_stakeholders_and_voc()})


@tqm_qfd_bp.route("/api/qfd/house-of-quality", methods=["GET"])
def qfd_house_of_quality():
    return jsonify({"success": True, **qfd_service.compute_house_of_quality()})


@tqm_qfd_bp.route("/api/exports/excel/stakeholders-voc", methods=["GET"])
def download_stakeholders_excel():
    pre_built = PROJECT_ROOT / "Stakeholders_Roles_and_VoC_Matrix.xlsx"
    if pre_built.exists():
        target = pre_built
    else:
        tmp = Path(tempfile.gettempdir()) / "Stakeholders_Roles_and_VoC_Matrix.xlsx"
        target = generate_stakeholder_voc_workbook(tmp)
    return send_file(
        str(target),
        as_attachment=True,
        download_name="Stakeholders_Roles_and_VoC_Matrix.xlsx",
        mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )


@tqm_qfd_bp.route("/api/exports/excel/house-of-quality", methods=["GET"])
def download_hoq_excel():
    pre_built = PROJECT_ROOT / "House_of_Quality_QFD_Benchmark.xlsx"
    if pre_built.exists():
        target = pre_built
    else:
        tmp = Path(tempfile.gettempdir()) / "House_of_Quality_QFD_Benchmark.xlsx"
        target = generate_house_of_quality_workbook(tmp)
    return send_file(
        str(target),
        as_attachment=True,
        download_name="House_of_Quality_QFD_Benchmark.xlsx",
        mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )


@tqm_qfd_bp.route("/api/exports/pdf/viva-guide", methods=["GET"])
def download_hinglish_viva_pdf():
    pre_built = PROJECT_ROOT / "Inventory_TQM_Viva_and_Hosting_Guide_Hinglish.pdf"
    if not pre_built.exists():
        pre_built = PROJECT_ROOT / "docs" / "Inventory_TQM_Viva_and_Hosting_Guide_Hinglish.pdf"
    if not pre_built.exists():
        return jsonify({"success": False, "message": "Viva guide PDF not generated yet."}), 404
    return send_file(
        str(pre_built),
        as_attachment=True,
        download_name="Inventory_TQM_Viva_and_Hosting_Guide_Hinglish.pdf",
        mimetype="application/pdf",
    )
