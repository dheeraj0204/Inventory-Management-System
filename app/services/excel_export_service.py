"""Executive Excel Workbook Generator for 10-Role Stakeholder VoC and QFD House of Quality Benchmark."""

from pathlib import Path
from typing import Union
import xlsxwriter
from app.services.qfd_service import (
    COMPETITOR_PLATFORMS,
    HOQ_RELATIONSHIPS,
    HOQ_ROOF_CORRELATIONS,
    HOW_METRICS,
    MARKET_FEATURE_BENCHMARK,
    VOC_CATALOG,
    qfd_service,
)


ALL_PERMISSION_KEYS = [
    ("catalog_read", "View Catalog"),
    ("catalog_write", "Create/Edit Item"),
    ("catalog_delete", "Delete Item"),
    ("stock_adjust", "Adjust Stock"),
    ("po_manage", "Manage POs"),
    ("grn_inspect", "GRN Quality Gate"),
    ("warehouse_transfer", "Bin Transfers"),
    ("dispatch_issue", "Sales Dispatch"),
    ("stocktake_reconcile", "Cycle Stocktake"),
    ("quarantine_writeoff", "Quarantine/Scrap"),
    ("tqm_manage", "TQM & QFD Hub"),
    ("finance_valuation", "Finance Valuation"),
    ("audit_read", "Audit Ledger"),
    ("vendor_portal", "Vendor Portal Sync"),
]


def generate_stakeholder_voc_workbook(output_path: Union[str, Path]) -> Path:
    """Generates formatted Workbook 1: 10 Implemented Stakeholder Roles, RBAC Matrix, and 24 Voice of Customer entries."""
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    data = qfd_service.get_stakeholders_and_voc()
    roles = data["roles"]

    wb = xlsxwriter.Workbook(str(out))

    # Styles
    f_title = wb.add_format({
        "bold": True, "font_size": 16, "font_color": "#FFFFFF", "bg_color": "#1E1B4B",
        "align": "left", "valign": "vcenter", "border": 1,
    })
    f_sub = wb.add_format({
        "italic": True, "font_size": 10, "font_color": "#E0E7FF", "bg_color": "#312E81",
        "align": "left", "valign": "vcenter", "border": 1,
    })
    f_sec = wb.add_format({
        "bold": True, "font_size": 11, "font_color": "#FFFFFF", "bg_color": "#0F172A",
        "align": "left", "valign": "vcenter", "border": 1,
    })
    f_hdr = wb.add_format({
        "bold": True, "font_size": 10, "font_color": "#FFFFFF", "bg_color": "#3730A3",
        "align": "center", "valign": "vcenter", "text_wrap": True, "border": 1,
    })
    f_cell = wb.add_format({
        "font_size": 9.5, "valign": "vcenter", "text_wrap": True, "border": 1,
    })
    f_center = wb.add_format({
        "font_size": 9.5, "align": "center", "valign": "vcenter", "border": 1,
    })
    f_bold = wb.add_format({
        "bold": True, "font_size": 9.5, "valign": "vcenter", "text_wrap": True, "border": 1, "bg_color": "#F8FAFC",
    })
    f_yes = wb.add_format({
        "bold": True, "font_size": 10, "align": "center", "valign": "vcenter",
        "font_color": "#065F46", "bg_color": "#D1FAE5", "border": 1,
    })
    f_no = wb.add_format({
        "font_size": 9.5, "align": "center", "valign": "vcenter",
        "font_color": "#94A3B8", "bg_color": "#F8FAFC", "border": 1,
    })
    f_imp5 = wb.add_format({
        "bold": True, "font_size": 10, "align": "center", "valign": "vcenter",
        "font_color": "#FFFFFF", "bg_color": "#059669", "border": 1,
    })
    f_imp4 = wb.add_format({
        "bold": True, "font_size": 10, "align": "center", "valign": "vcenter",
        "font_color": "#1E3A8A", "bg_color": "#DBEAFE", "border": 1,
    })
    f_portal_user = wb.add_format({
        "bold": True, "font_size": 9, "align": "center", "valign": "vcenter",
        "font_color": "#1E40AF", "bg_color": "#DBEAFE", "border": 1,
    })
    f_portal_vendor = wb.add_format({
        "bold": True, "font_size": 9, "align": "center", "valign": "vcenter",
        "font_color": "#9F1239", "bg_color": "#FFE4E6", "border": 1,
    })
    f_kpi_lbl = wb.add_format({
        "bold": True, "font_size": 10, "font_color": "#334155", "bg_color": "#F1F5F9", "border": 1,
    })
    f_kpi_val = wb.add_format({
        "bold": True, "font_size": 13, "font_color": "#3730A3", "bg_color": "#EEF2FF",
        "align": "center", "valign": "vcenter", "border": 1,
    })

    # =========================================================================
    # SHEET 1: EXECUTIVE OVERVIEW & ROLE-TO-VOC SUMMARY
    # =========================================================================
    ws1 = wb.add_worksheet("1_Overview_&_Summary")
    ws1.freeze_panes(8, 0)
    ws1.set_column("A:A", 16)
    ws1.set_column("B:B", 30)
    ws1.set_column("C:C", 26)
    ws1.set_column("D:D", 28)
    ws1.set_column("E:E", 16)
    ws1.set_column("F:F", 20)
    ws1.set_column("G:G", 48)

    ws1.set_row(0, 30)
    ws1.set_row(1, 20)
    ws1.merge_range("A1:G1", "INVENTORY MANAGEMENT SYSTEM (TQM v2.0) — STAKEHOLDER ROLES & VOICE OF CUSTOMER MATRIX", f_title)
    ws1.merge_range("A2:G2", "Comprehensive Mapping of 10 Implemented Roles, Dual User/Vendor Portals, Granular RBAC & 24 Voice of Customer (VoC) Drivers", f_sub)

    kpis = [
        ("Implemented Roles", len(roles)),
        ("Total VoC Statements", len(VOC_CATALOG)),
        ("Dedicated Portals", "2 (User + Vendor)"),
        ("ERP Process Modules", 10),
    ]
    ws1.set_row(3, 24)
    ws1.write("A4", "Implemented Roles", f_kpi_lbl)
    ws1.write("B4", len(roles), f_kpi_val)
    ws1.write("C4", "Voice of Customer Items", f_kpi_lbl)
    ws1.write("D4", len(VOC_CATALOG), f_kpi_val)
    ws1.write("E4", "Portal Separation", f_kpi_lbl)
    ws1.merge_range("F4:G4", "Operations User Portal + Live Vendor Partner Portal", f_kpi_val)

    ws1.set_row(6, 22)
    ws1.merge_range("A7:G7", "STAKEHOLDER ROLE SUMMARY & VOICE OF CUSTOMER COVERAGE", f_sec)
    headers_s1 = [
        "Role Code", "Stakeholder Title", "Assigned Portal",
        "Department", "VoC Count", "Demo Login (1-Click)", "Primary Operational Responsibility (What They Do)",
    ]
    ws1.set_row(7, 28)
    for col, h in enumerate(headers_s1):
        ws1.write(7, col, h, f_hdr)

    for idx, r in enumerate(roles):
        row = 8 + idx
        ws1.set_row(row, 28)
        ws1.write(row, 0, r["code"], f_bold)
        ws1.write(row, 1, r["display_name"], f_cell)
        p_fmt = f_portal_vendor if r["portal_type"] == "vendor" else f_portal_user
        p_txt = "Vendor Partner Portal" if r["portal_type"] == "vendor" else "User Operations Portal"
        ws1.write(row, 2, p_txt, p_fmt)
        ws1.write(row, 3, r["department"], f_cell)
        ws1.write(row, 4, r["voc_count"], f_center)
        ws1.write(row, 5, f"{r['demo_username']} / {r['demo_password']}", f_center)
        ws1.write(row, 6, r["description"], f_cell)

    tot_row = 8 + len(roles)
    ws1.set_row(tot_row, 24)
    ws1.merge_range(tot_row, 0, tot_row, 3, "TOTAL IMPLEMENTED STAKEHOLDER ROLES & VOC COVERAGE", f_hdr)
    ws1.write_formula(tot_row, 4, f"=SUM(E9:E{tot_row})", f_kpi_val)
    ws1.merge_range(tot_row, 5, tot_row, 6, "All 10 Roles Live & Testable in Web Application", f_kpi_lbl)

    # =========================================================================
    # SHEET 2: 10 IMPLEMENTED ROLES & 14-CAPABILITY RBAC PERMISSION MATRIX
    # =========================================================================
    ws2 = wb.add_worksheet("2_10_Roles_RBAC_Matrix")
    ws2.freeze_panes(4, 3)
    ws2.set_row(0, 28)
    ws2.set_row(1, 20)
    last_col_s2 = 3 + len(ALL_PERMISSION_KEYS)
    ws2.merge_range(0, 0, 0, last_col_s2, "10 IMPLEMENTED STAKEHOLDER ROLES — GRANULAR RBAC PERMISSION & PORTAL ISOLATION MATRIX", f_title)
    ws2.merge_range(1, 0, 1, last_col_s2, "Legend:  ✔ = Authorized & Active in Role Workspace    |    — = Restricted / Hidden by Poka-Yoke Access Guard", f_sub)

    ws2.set_column(0, 0, 20)
    ws2.set_column(1, 1, 28)
    ws2.set_column(2, 2, 22)
    ws2.set_column(3, 3, 18)
    ws2.set_column(4, last_col_s2, 13)

    ws2.set_row(3, 34)
    base_hdrs = ["Role Code", "Stakeholder Display Name", "Workspace Portal", "Default Landing View"]
    for c, h in enumerate(base_hdrs):
        ws2.write(3, c, h, f_hdr)
    for idx, (_, plabel) in enumerate(ALL_PERMISSION_KEYS):
        ws2.write(3, 4 + idx, plabel, f_hdr)

    for r_idx, r in enumerate(roles):
        row = 4 + r_idx
        ws2.set_row(row, 24)
        ws2.write(row, 0, r["code"], f_bold)
        ws2.write(row, 1, r["display_name"], f_cell)
        ws2.write(
            row, 2,
            "Vendor Partner Portal" if r["portal_type"] == "vendor" else "User Operations Portal",
            f_portal_vendor if r["portal_type"] == "vendor" else f_portal_user,
        )
        ws2.write(row, 3, r["default_section"].upper(), f_center)
        r_perms = set(r["permissions"])
        for p_idx, (pkey, _) in enumerate(ALL_PERMISSION_KEYS):
            granted = (pkey in r_perms) or (r["code"] == "Admin" and pkey != "vendor_portal")
            if r["code"] == "Admin" and pkey == "vendor_portal":
                ws2.write(row, 4 + p_idx, "Preview", f_portal_user)
            elif granted:
                ws2.write(row, 4 + p_idx, "✔", f_yes)
            else:
                ws2.write(row, 4 + p_idx, "—", f_no)

    # =========================================================================
    # SHEET 3: 24 VOICE OF CUSTOMER (VOC) STATEMENTS & CTQ MAPPING
    # =========================================================================
    ws3 = wb.add_worksheet("3_Voice_of_Customer_24_VoCs")
    ws3.freeze_panes(4, 3)
    ws3.set_row(0, 28)
    ws3.set_row(1, 20)

    col_widths_s3 = [10, 20, 26, 28, 46, 36, 34, 14, 38, 36]
    voc_headers = [
        "VoC ID", "Role Code", "Stakeholder Persona", "ERP Process Module",
        "Verbatim Voice of Customer (What Stakeholder Says)",
        "Translated Customer Need (WHAT)",
        "Critical-to-Quality (CTQ) Target Metric",
        "Customer Rating (1-5)",
        "Implemented IMS Feature (HOW We Deliver)",
        "Poka-Yoke / Error Prevention Control",
    ]
    ws3.merge_range("A1:J1", "VOICE OF CUSTOMER (VoC) MASTER REGISTER — 24 REQUIREMENTS ACROSS 10 STAKEHOLDER ROLES", f_title)
    ws3.merge_range("A2:J2", "Customer Importance Scale:  5 = Critical Mission-Blocker   |   4 = High Operational Priority   |   3 = Standard Expectation", f_sub)

    for idx, w in enumerate(col_widths_s3):
        ws3.set_column(idx, idx, w)

    ws3.set_row(3, 32)
    for col, h in enumerate(voc_headers):
        ws3.write(3, col, h, f_hdr)

    for idx, v in enumerate(VOC_CATALOG):
        row = 4 + idx
        ws3.set_row(row, 38)
        ws3.write(row, 0, v["voc_id"], f_bold)
        ws3.write(row, 1, v["role_code"], f_center)
        ws3.write(row, 2, v["role_display"], f_cell)
        ws3.write(row, 3, v["process_module"], f_cell)
        ws3.write(row, 4, f"\"{v['verbatim_quote']}\"", f_cell)
        ws3.write(row, 5, v["customer_need"], f_bold)
        ws3.write(row, 6, v["ctq_metric"], f_cell)
        imp = v["importance"]
        ws3.write(row, 7, imp, f_imp5 if imp >= 5 else f_imp4)
        ws3.write(row, 8, v["implemented_feature"], f_cell)
        ws3.write(row, 9, v["poka_yoke_control"], f_cell)

    end_r = 4 + len(VOC_CATALOG)
    ws3.set_row(end_r, 24)
    ws3.merge_range(end_r, 0, end_r, 6, "AVERAGE CUSTOMER IMPORTANCE RATING ACROSS ALL 24 VOC ITEMS", f_hdr)
    ws3.write_formula(end_r, 7, f"=ROUND(AVERAGE(H5:H{end_r}), 2)", f_kpi_val)
    ws3.merge_range(end_r, 8, end_r, 9, "100% of VoC Requirements Implemented & Verified", f_yes)

    # =========================================================================
    # SHEET 4: MODULE ALLOCATION & STAKEHOLDER OWNERSHIP MATRIX
    # =========================================================================
    ws4 = wb.add_worksheet("4_Module_Allocation")
    ws4.freeze_panes(4, 2)
    ws4.set_row(0, 28)
    ws4.set_row(1, 20)
    ws4.merge_range("A1:G1", "MODULE ALLOCATION MATRIX — 10 CORE ERP & TQM MODULES MAPPED TO STAKEHOLDER ROLES", f_title)
    ws4.merge_range("A2:G2", "Clear Ownership, Collaborating Roles, Priority Tier, and Mistake-Proofing Controls across User & Vendor Portals", f_sub)

    ws4_widths = [12, 30, 24, 34, 16, 36, 16]
    for idx, w in enumerate(ws4_widths):
        ws4.set_column(idx, idx, w)

    ws4.set_row(3, 30)
    ws4_hdrs = [
        "Module ID", "ERP / TQM Module Name", "Primary Owner Role",
        "Collaborating Stakeholder Roles", "Priority Tier",
        "Core Poka-Yoke & Validation Controls", "Implementation Status",
    ]
    for c, h in enumerate(ws4_hdrs):
        ws4.write(3, c, h, f_hdr)

    module_allocations = [
        ("MOD-01", "Item Master & Classification", "Admin / Manager", "Procurement, Staff, Vendor (Read Sync)", "P0 - Core", "Regex SKU mask, UNIQUE SKU index, 6-category dropdown", "Live & Verified"),
        ("MOD-02", "Purchase & Supplier Management", "Procurement_Officer", "Manager, Vendor Partner, Finance_Analyst", "P0 - Core", "Foreign-key product link, PO state lock after GRN", "Live & Verified"),
        ("MOD-03", "Goods Receipt & Quality Gate (GRN)", "Quality_Inspector", "Warehouse_Supervisor, Procurement_Officer", "P0 - Core", "Accepted + Rejected == Received balance gate, auto-quarantine", "Live & Verified"),
        ("MOD-04", "Storage & Stock Location Management", "Warehouse_Supervisor", "Quality_Inspector, Staff", "P1 - High", "Controlled 8-zone warehouse storage bin taxonomy", "Live & Verified"),
        ("MOD-05", "Material Issue, Sales & Dispatch", "Dispatch_Coordinator", "Warehouse_Supervisor, Finance_Analyst", "P0 - Core", "Hard negative-stock block (qty <= available stock)", "Live & Verified"),
        ("MOD-06", "Stock Transfer & Returns", "Dispatch_Coordinator", "Warehouse_Supervisor, Staff", "P1 - High", "Mandatory RMA/slip reference & atomic movement log", "Live & Verified"),
        ("MOD-07", "Reorder & Stock-Level Management", "Manager", "Procurement_Officer, Vendor Partner", "P0 - Core", "Real-time <= reorder_level alerts & restock suggestions", "Live & Verified"),
        ("MOD-08", "Physical Stocktaking & Reconciliation", "Stock_Auditor", "Manager, Admin", "P1 - High", "Server-computed variance (Physical - System) + audit log", "Live & Verified"),
        ("MOD-09", "Damaged, Expired & Obsolete Stock", "Warehouse_Supervisor", "Quality_Inspector, Finance_Analyst", "P1 - High", "Quarantine cap <= active stock & auto ₹ loss calculation", "Live & Verified"),
        ("MOD-10", "TQM, QFD & Vendor Portal Sync", "Quality_Inspector / Admin", "All 10 Stakeholder Roles", "P0 - Core", "Live CTQ, Pareto 80/20, FMEA RPN, HoQ & 0ms Vendor sync", "Live & Verified"),
    ]
    for idx, m in enumerate(module_allocations):
        r = 4 + idx
        ws4.set_row(r, 28)
        ws4.write(r, 0, m[0], f_bold)
        ws4.write(r, 1, m[1], f_bold)
        ws4.write(r, 2, m[2], f_center)
        ws4.write(r, 3, m[3], f_cell)
        ws4.write(r, 4, m[4], f_imp5 if "P0" in m[4] else f_imp4)
        ws4.write(r, 5, m[5], f_cell)
        ws4.write(r, 6, m[6], f_yes)

    # =========================================================================
    # SHEET 5: SOFTWARE REQUIREMENTS SPECIFICATION (SRS) TRACEABILITY
    # =========================================================================
    ws5 = wb.add_worksheet("5_SRS_Requirements")
    ws5.freeze_panes(4, 2)
    ws5.set_row(0, 28)
    ws5.set_row(1, 20)
    ws5.merge_range("A1:G1", "SOFTWARE REQUIREMENTS SPECIFICATION (SRS) — TRACEABILITY FROM STAKEHOLDER VoC TO SYSTEM", f_title)
    ws5.merge_range("A2:G2", "Functional & Non-Functional Requirements Mapped to Stakeholder Roles, Modules, and Automated Verification", f_sub)

    ws5_widths = [12, 16, 26, 44, 24, 14, 22]
    for idx, w in enumerate(ws5_widths):
        ws5.set_column(idx, idx, w)

    ws5.set_row(3, 30)
    ws5_hdrs = [
        "SRS ID", "Req Type", "Requirement Title", "Detailed Specification",
        "Mapped Role(s) & VoC", "Priority", "Verification Method",
    ]
    for c, h in enumerate(ws5_hdrs):
        ws5.write(3, c, h, f_hdr)

    srs_items = [
        ("SRS-01", "Functional", "10-Role RBAC & Portal Routing", "Authenticate users via PBKDF2-SHA256 and route internal roles to User Portal and Vendor role to Vendor Portal.", "Admin, Vendor (VOC-01, 22)", "Critical", "Pytest test_rbac_roles.py"),
        ("SRS-02", "Functional", "Item Master CRUD & SKU Uniqueness", "Create, view, edit, and delete products with auto PRD-ID, regex SKU validation, and UNIQUE constraint.", "Manager, Staff (VOC-06, 20)", "Critical", "Pytest test_product_service.py"),
        ("SRS-03", "Functional", "Purchase Order Lifecycle", "Raise POs pre-filled from Item Master and sync status (Sent -> Accepted -> Dispatched -> GRN Completed).", "Procurement, Vendor (VOC-07, 08)", "Critical", "Pytest test_erp_workflows.py"),
        ("SRS-04", "Functional", "GRN Quality Inspection Gate", "Enforce Accepted + Rejected == Received; add only accepted units to stock and auto-quarantine rejects.", "Quality_Inspector (VOC-09, 11)", "Critical", "Pytest test_grn_edge_cases.py"),
        ("SRS-05", "Functional", "Multi-Bin Storage & Transfers", "Assign every SKU to 1 of 8 standardized warehouse bins and log atomic bin-to-bin transfers.", "Warehouse_Supervisor (VOC-12)", "High", "Pytest test_logistics_edge_cases.py"),
        ("SRS-06", "Functional", "Negative-Stock Dispatch Block", "Reject any outbound sales dispatch or issue exceeding available stock at both service and SQLite CHECK level.", "Dispatch_Coordinator (VOC-14)", "Critical", "Pytest test_erp_workflows.py"),
        ("SRS-07", "Functional", "Cycle Stocktaking Reconciliation", "Compute variance = Physical - System server-side and atomically reconcile stock ledger with audit entry.", "Stock_Auditor (VOC-16)", "High", "Pytest test_stocktake_edge_cases.py"),
        ("SRS-08", "Functional", "Damaged & Quarantine Loss Tracking", "Deduct damaged/expired/obsolete units from sellable stock and auto-compute ₹ financial loss.", "Finance_Analyst (VOC-13, 19)", "High", "Pytest test_quarantine_edge_cases.py"),
        ("SRS-09", "Functional", "Live User-to-Vendor Catalog Sync", "Expose real-time User inventory, urgency tiers, and restock suggestions to the Vendor Partner Portal.", "Vendor (VOC-22, 23, 24)", "Critical", "Pytest test_vendor_sync_api.py"),
        ("SRS-10", "Non-Functional", "Immutable JSON Diff Audit Trail", "Log every CREATE, UPDATE, STOCK_ADJUSTMENT, and DELETE with before/after JSON diffs and mandatory reason.", "Admin, Auditor (VOC-02, 17)", "Critical", "Pytest test_audit_service.py"),
        ("SRS-11", "Non-Functional", "ACID SQLite WAL Concurrency", "Use SQLite WAL mode, foreign keys, and atomic transaction context managers under persistent DATA_DIR.", "Admin (VOC-03)", "High", "Pytest test_inventory_service.py"),
        ("SRS-12", "Non-Functional", "TQM & QFD Analytics Export", "Provide live CTQ, Pareto 80/20, FMEA RPN, HoQ matrix, and formatted OpenXML .xlsx / .pdf exports.", "Quality_Inspector (VOC-10)", "High", "Pytest test_qfd_and_excel.py"),
    ]
    for idx, s in enumerate(srs_items):
        r = 4 + idx
        ws5.set_row(r, 30)
        ws5.write(r, 0, s[0], f_bold)
        ws5.write(r, 1, s[1], f_portal_user if s[1] == "Functional" else f_portal_vendor)
        ws5.write(r, 2, s[2], f_bold)
        ws5.write(r, 3, s[3], f_cell)
        ws5.write(r, 4, s[4], f_center)
        ws5.write(r, 5, s[5], f_imp5 if s[5] == "Critical" else f_imp4)
        ws5.write(r, 6, s[6], f_cell)

    # =========================================================================
    # SHEET 6: FMEA (FAILURE MODE AND EFFECTS ANALYSIS) MATRIX
    # =========================================================================
    ws6 = wb.add_worksheet("6_FMEA_Risk_Analysis")
    ws6.freeze_panes(4, 2)
    ws6.set_row(0, 28)
    ws6.set_row(1, 20)
    ws6.merge_range("A1:L1", "FAILURE MODE AND EFFECTS ANALYSIS (FMEA) — INVENTORY DATA ACCURACY & QUALITY RISK REGISTER", f_title)
    ws6.merge_range("A2:L2", "RPN (Risk Priority Number) = Severity (S: 1-10) × Occurrence (O: 1-10) × Detection (D: 1-10)  |  Higher RPN = Higher Risk Priority", f_sub)

    ws6_widths = [20, 24, 30, 30, 24, 8, 8, 8, 10, 32, 18, 14]
    for idx, w in enumerate(ws6_widths):
        ws6.set_column(idx, idx, w)

    ws6.set_row(3, 32)
    ws6_hdrs = [
        "Process Step", "Potential Failure Mode", "Potential Effect of Failure",
        "Potential Root Cause", "Existing Controls",
        "Severity (S)", "Occurrence (O)", "Detection (D)", "RPN (S×O×D)",
        "Recommended Poka-Yoke Action", "Owner", "Status",
    ]
    for c, h in enumerate(ws6_hdrs):
        ws6.write(3, c, h, f_hdr)

    fmea_rows = [
        ("Product Registration", "Malformed SKU Entered", "Barcode scan fails at dispatch; item cannot be tracked", "Manual typo by clerk during rapid receipt entry", "Visual check by operator", 7, 6, 6, "Implement automated SKU regex mask and verification button", "Quality Lead", "Implemented"),
        ("Stock Receipt", "Negative Quantity Entry", "Corrupts inventory valuation and causes false reorder signals", "Clerk enters signed number (-10) instead of outward transaction", "None in legacy system", 8, 5, 5, "Enforce SQLite CHECK (quantity >= 0) and service validator", "Software SDE", "Implemented"),
        ("Category Assignment", "Category Inconsistency", "Distorted category Pareto and inventory financial reports", "Free-form text input with inconsistent spelling variations", "Manual Excel review", 5, 7, 5, "Enforce controlled dropdown list with fixed master categories", "UI Designer", "Implemented"),
        ("Product Deletion", "Accidental Catalog Deletion", "Permanent data loss; orphaned historical inventory items", "Accidental click on Delete button without safeguard", "None in legacy system", 9, 3, 6, "Introduce confirmation modal with explicit item details and audit trail", "Quality Lead", "Implemented"),
        ("Stock Adjustment", "Unaccounted Stock Variance", "Physical and software inventory desynchronization", "Adjustments made without documenting reason or authorizer", "Periodic annual audit", 8, 4, 4, "Mandate stock movement transaction log with reason requirement", "Operations Manager", "Implemented"),
        ("GRN Inspection", "Defective Batch Enters Stock", "Customer returns & production line failures from bad vendor parts", "Vendor delivery added to stock without quality inspection gate", "Random spot checks", 9, 4, 5, "Enforce Accepted + Rejected == Received gate & auto-quarantine", "Quality Inspector", "Implemented"),
    ]
    for idx, f in enumerate(fmea_rows):
        r = 4 + idx
        xl_r = r + 1
        ws6.set_row(r, 32)
        ws6.write(r, 0, f[0], f_bold)
        ws6.write(r, 1, f[1], f_bold)
        ws6.write(r, 2, f[2], f_cell)
        ws6.write(r, 3, f[3], f_cell)
        ws6.write(r, 4, f[4], f_cell)
        ws6.write_number(r, 5, f[5], f_center)
        ws6.write_number(r, 6, f[6], f_center)
        ws6.write_number(r, 7, f[7], f_center)
        ws6.write_formula(r, 8, f"=F{xl_r}*G{xl_r}*H{xl_r}", f_imp5 if (f[5]*f[6]*f[7]) >= 200 else f_imp4)
        ws6.write(r, 9, f[8], f_cell)
        ws6.write(r, 10, f[9], f_center)
        ws6.write(r, 11, f[10], f_yes)

    wb.close()
    return out


def generate_house_of_quality_workbook(output_path: Union[str, Path]) -> Path:
    """Generates formatted Workbook 2: QFD House of Quality (WHATs vs HOWs, Ratings Formulas, Roof, & 6-Platform Market Benchmark)."""
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    hoq = qfd_service.compute_house_of_quality()

    wb = xlsxwriter.Workbook(str(out))

    # Formats
    f_title = wb.add_format({
        "bold": True, "font_size": 15, "font_color": "#FFFFFF", "bg_color": "#0F172A",
        "align": "left", "valign": "vcenter", "border": 1,
    })
    f_sub = wb.add_format({
        "italic": True, "font_size": 9.5, "font_color": "#CBD5E1", "bg_color": "#1E293B",
        "align": "left", "valign": "vcenter", "border": 1,
    })
    f_what_hdr = wb.add_format({
        "bold": True, "font_size": 9.5, "font_color": "#FFFFFF", "bg_color": "#312E81",
        "align": "center", "valign": "vcenter", "text_wrap": True, "border": 1,
    })
    f_how_hdr = wb.add_format({
        "bold": True, "font_size": 9, "font_color": "#FFFFFF", "bg_color": "#0369A1",
        "align": "center", "valign": "vcenter", "text_wrap": True, "border": 1,
    })
    f_dir_hdr = wb.add_format({
        "bold": True, "font_size": 9, "font_color": "#0C4A6E", "bg_color": "#E0F2FE",
        "align": "center", "valign": "vcenter", "border": 1,
    })
    f_tgt_hdr = wb.add_format({
        "italic": True, "font_size": 8.5, "font_color": "#334155", "bg_color": "#F1F5F9",
        "align": "center", "valign": "vcenter", "text_wrap": True, "border": 1,
    })
    f_comp_hdr = wb.add_format({
        "bold": True, "font_size": 9, "font_color": "#FFFFFF", "bg_color": "#065F46",
        "align": "center", "valign": "vcenter", "text_wrap": True, "border": 1,
    })
    f_cell = wb.add_format({
        "font_size": 9, "valign": "vcenter", "text_wrap": True, "border": 1,
    })
    f_bold = wb.add_format({
        "bold": True, "font_size": 9, "valign": "vcenter", "text_wrap": True, "border": 1, "bg_color": "#F8FAFC",
    })
    f_center = wb.add_format({
        "font_size": 9, "align": "center", "valign": "vcenter", "border": 1,
    })
    f_imp = wb.add_format({
        "bold": True, "font_size": 10, "align": "center", "valign": "vcenter",
        "font_color": "#FFFFFF", "bg_color": "#4F46E5", "border": 1,
    })
    # QFD Relationship Weight styles (9=Strong, 3=Moderate, 1=Weak, 0=None)
    f_rel9 = wb.add_format({
        "bold": True, "font_size": 10, "align": "center", "valign": "vcenter",
        "font_color": "#FFFFFF", "bg_color": "#059669", "border": 1,
    })
    f_rel3 = wb.add_format({
        "bold": True, "font_size": 10, "align": "center", "valign": "vcenter",
        "font_color": "#0C4A6E", "bg_color": "#BAE6FD", "border": 1,
    })
    f_rel1 = wb.add_format({
        "bold": True, "font_size": 9.5, "align": "center", "valign": "vcenter",
        "font_color": "#92400E", "bg_color": "#FEF3C7", "border": 1,
    })
    f_rel0 = wb.add_format({
        "font_size": 8.5, "align": "center", "valign": "vcenter",
        "font_color": "#CBD5E1", "bg_color": "#FFFFFF", "border": 1,
    })
    f_score = wb.add_format({
        "bold": True, "font_size": 10, "align": "center", "valign": "vcenter",
        "font_color": "#1E1B4B", "bg_color": "#E0E7FF", "border": 1, "num_format": "0.0",
    })
    f_pct = wb.add_format({
        "bold": True, "font_size": 9.5, "align": "center", "valign": "vcenter",
        "font_color": "#065F46", "bg_color": "#D1FAE5", "border": 1, "num_format": "0.0%",
    })
    f_rank = wb.add_format({
        "bold": True, "font_size": 10.5, "align": "center", "valign": "vcenter",
        "font_color": "#FFFFFF", "bg_color": "#1E1B4B", "border": 1,
    })
    f_comp_our = wb.add_format({
        "bold": True, "font_size": 9.5, "align": "center", "valign": "vcenter",
        "font_color": "#065F46", "bg_color": "#ECFDF5", "border": 1,
    })
    f_roof_pp = wb.add_format({
        "bold": True, "font_size": 10, "align": "center", "valign": "vcenter",
        "font_color": "#FFFFFF", "bg_color": "#059669", "border": 1,
    })
    f_roof_p = wb.add_format({
        "bold": True, "font_size": 10, "align": "center", "valign": "vcenter",
        "font_color": "#065F46", "bg_color": "#D1FAE5", "border": 1,
    })
    f_roof_neg = wb.add_format({
        "bold": True, "font_size": 10, "align": "center", "valign": "vcenter",
        "font_color": "#991B1B", "bg_color": "#FEE2E2", "border": 1,
    })
    f_roof_diag = wb.add_format({
        "bold": True, "font_size": 9, "align": "center", "valign": "vcenter",
        "font_color": "#FFFFFF", "bg_color": "#334155", "border": 1,
    })

    # =========================================================================
    # SHEET 1: COMPLETE QFD HOUSE OF QUALITY MATRIX
    # =========================================================================
    ws1 = wb.add_worksheet("1_House_of_Quality_Matrix")
    ws1.freeze_panes(8, 4)

    num_hows = len(HOW_METRICS)  # 12 -> Columns E (4) through P (15)
    col_row_impact = 4 + num_hows  # Q (16)
    col_comp_start = col_row_impact + 1  # R (17) through W (22)
    last_col = col_comp_start + len(COMPETITOR_PLATFORMS) - 1

    ws1.set_column(0, 0, 10)  # VoC ID
    ws1.set_column(1, 1, 19)  # Role
    ws1.set_column(2, 2, 38)  # Customer Requirement (WHAT)
    ws1.set_column(3, 3, 12)  # Importance Rating (1-5)
    ws1.set_column(4, 4 + num_hows - 1, 13)  # 12 HOWs
    ws1.set_column(col_row_impact, col_row_impact, 14)  # Row Weighted Score
    ws1.set_column(col_comp_start, last_col, 14)  # 6 Competitors

    ws1.set_row(0, 28)
    ws1.set_row(1, 20)
    ws1.set_row(2, 20)
    ws1.merge_range(0, 0, 0, last_col, "HOUSE OF QUALITY (QFD) — VOICE OF CUSTOMER (WHATs) vs ENGINEERING METRICS (HOWs) & MARKET BENCHMARK", f_title)
    ws1.merge_range(1, 0, 1, last_col, "Relationship Rating Scale:   9 = Strong Link (●)   |   3 = Moderate Link (○)   |   1 = Weak Link (△)   |   0 = No Direct Link   ||   Customer Rating: 1 (Low) to 5 (Critical)", f_sub)
    ws1.merge_range(2, 0, 2, 3, "LEFT WING: VOICE OF CUSTOMER (24 WHATs)", f_what_hdr)
    ws1.merge_range(2, 4, 2, 4 + num_hows - 1, "CEILING: 12 MEASURABLE ENGINEERING / DESIGN METRICS (HOWs)", f_how_hdr)
    ws1.write(2, col_row_impact, "VOC IMPACT", f_what_hdr)
    ws1.merge_range(2, col_comp_start, 2, last_col, "RIGHT WING: CUSTOMER COMPETITIVE BENCHMARK (1-5 RATING)", f_comp_hdr)

    # Rows 4, 5, 6, 7: HOW ID, Direction, Metric Name, Target Value
    ws1.set_row(4, 20)
    ws1.set_row(5, 20)
    ws1.set_row(6, 42)
    ws1.set_row(7, 24)

    ws1.merge_range(4, 0, 7, 0, "VoC ID", f_what_hdr)
    ws1.merge_range(4, 1, 7, 1, "Stakeholder Role (10 Roles)", f_what_hdr)
    ws1.merge_range(4, 2, 7, 2, "Voice of Customer Requirement (WHAT They Do & Need)", f_what_hdr)
    ws1.merge_range(4, 3, 7, 3, "Customer Rating (1-5)", f_what_hdr)
    ws1.merge_range(4, col_row_impact, 7, col_row_impact, "Weighted VoC Score", f_what_hdr)

    for idx, h in enumerate(HOW_METRICS):
        c = 4 + idx
        ws1.write(4, c, h["how_id"], f_how_hdr)
        ws1.write(5, c, h["direction"], f_dir_hdr)
        ws1.write(6, c, h["metric_name"], f_how_hdr)
        ws1.write(7, c, f"Target: {h['target']}", f_tgt_hdr)

    for idx, comp in enumerate(COMPETITOR_PLATFORMS):
        c = col_comp_start + idx
        ws1.merge_range(4, c, 7, c, comp["label"], f_comp_hdr)

    # Rows 8..31 (Excel rows 9..32): 24 VoCs
    start_row = 8
    first_how_col_ltr = xlsxwriter.utility.xl_col_to_name(4)  # E
    last_how_col_ltr = xlsxwriter.utility.xl_col_to_name(4 + num_hows - 1)  # P

    for r_idx, voc in enumerate(VOC_CATALOG):
        r = start_row + r_idx
        xl_r = r + 1
        ws1.set_row(r, 26)
        ws1.write(r, 0, voc["voc_id"], f_bold)
        ws1.write(r, 1, voc["role_display"], f_cell)
        ws1.write(r, 2, voc["customer_need"], f_cell)
        ws1.write(r, 3, voc["importance"], f_imp)

        rels = HOQ_RELATIONSHIPS.get(voc["voc_id"], {})
        for h_idx, h in enumerate(HOW_METRICS):
            c = 4 + h_idx
            val = rels.get(h["how_id"], 0)
            fmt = f_rel9 if val == 9 else (f_rel3 if val == 3 else (f_rel1 if val == 1 else f_rel0))
            ws1.write_number(r, c, val, fmt)

        ws1.write_formula(r, col_row_impact, f"=D{xl_r}*SUM({first_how_col_ltr}{xl_r}:{last_how_col_ltr}{xl_r})", f_score)

        for c_idx, comp in enumerate(COMPETITOR_PLATFORMS):
            c = col_comp_start + c_idx
            rating = voc["benchmarks"].get(comp["key"], 0)
            ws1.write_number(r, c, rating, f_comp_our if c_idx == 0 else f_center)

    end_voc_row = start_row + len(VOC_CATALOG) - 1
    xl_start = start_row + 1
    xl_end = end_voc_row + 1

    # BASEMENT FOUNDATION: Live SUMPRODUCT Ratings-Driven Technical Importance, Relative %, Rank & Tech Benchmarks
    r_abs = end_voc_row + 2
    r_rel = end_voc_row + 3
    r_rnk = end_voc_row + 4
    ws1.set_row(r_abs, 26)
    ws1.set_row(r_rel, 24)
    ws1.set_row(r_rnk, 26)

    ws1.merge_range(r_abs, 0, r_abs, 2, "ABSOLUTE TECHNICAL IMPORTANCE = SUM(Customer Rating × Relationship Weight)", f_what_hdr)
    ws1.write_formula(r_abs, 3, f"=AVERAGE(D{xl_start}:D{xl_end})", f_score)

    ws1.merge_range(r_rel, 0, r_rel, 3, "RELATIVE TECHNICAL IMPORTANCE WEIGHT (%)", f_what_hdr)
    ws1.merge_range(r_rnk, 0, r_rnk, 3, "ENGINEERING PRIORITY RANK (1 = Highest Impact Driven by Ratings)", f_what_hdr)

    abs_xl = r_abs + 1
    impact_col_ltr = xlsxwriter.utility.xl_col_to_name(col_row_impact)

    for h_idx in range(num_hows):
        c = 4 + h_idx
        col_ltr = xlsxwriter.utility.xl_col_to_name(c)
        ws1.write_formula(r_abs, c, f"=SUMPRODUCT($D${xl_start}:$D${xl_end},{col_ltr}{xl_start}:{col_ltr}{xl_end})", f_score)
        ws1.write_formula(r_rel, c, f"={col_ltr}{abs_xl}/${impact_col_ltr}${abs_xl}", f_pct)
        ws1.write_formula(r_rnk, c, f"=RANK({col_ltr}{abs_xl},${first_how_col_ltr}${abs_xl}:${last_how_col_ltr}${abs_xl})", f_rank)

    ws1.write_formula(r_abs, col_row_impact, f"=SUM({first_how_col_ltr}{abs_xl}:{last_how_col_ltr}{abs_xl})", f_score)
    ws1.write_formula(r_rel, col_row_impact, f"=SUM({first_how_col_ltr}{r_rel+1}:{last_how_col_ltr}{r_rel+1})", f_pct)
    ws1.write(r_rnk, col_row_impact, "TOP 12", f_rank)

    # Competitor Weighted VoC Averages at bottom of Right Wing
    for c_idx in range(len(COMPETITOR_PLATFORMS)):
        c = col_comp_start + c_idx
        col_ltr = xlsxwriter.utility.xl_col_to_name(c)
        ws1.write_formula(
            r_abs, c,
            f"=SUMPRODUCT($D${xl_start}:$D${xl_end},{col_ltr}{xl_start}:{col_ltr}{xl_end})/SUM($D${xl_start}:$D${xl_end})",
            f_score,
        )
        ws1.write_formula(r_rel, c, f"={col_ltr}{abs_xl}/5", f_pct)
        first_comp_ltr = xlsxwriter.utility.xl_col_to_name(col_comp_start)
        last_comp_ltr = xlsxwriter.utility.xl_col_to_name(last_col)
        ws1.write_formula(r_rnk, c, f"=RANK({col_ltr}{abs_xl},${first_comp_ltr}${abs_xl}:${last_comp_ltr}${abs_xl})", f_rank)

    # Technical Engineering Benchmark Rows across 6 Competitors at the Base of the House
    tech_hdr_row = r_rnk + 2
    ws1.set_row(tech_hdr_row, 22)
    ws1.merge_range(tech_hdr_row, 0, tech_hdr_row, 4 + num_hows - 1, "TECHNICAL ENGINEERING BENCHMARK BASEMENT (ACTUAL MEASURED PLATFORM PERFORMANCE PER HOW METRIC)", f_how_hdr)
    for p_idx, comp in enumerate(COMPETITOR_PLATFORMS):
        tr = tech_hdr_row + 1 + p_idx
        ws1.set_row(tr, 22)
        ws1.merge_range(tr, 0, tr, 3, f"Benchmark: {comp['label']}", f_comp_our if p_idx == 0 else f_bold)
        for h_idx, h in enumerate(HOW_METRICS):
            val_str = h["tech_benchmarks"].get(comp["key"], "-")
            ws1.write(tr, 4 + h_idx, val_str, f_comp_our if p_idx == 0 else f_center)

    # =========================================================================
    # SHEET 2: TECHNICAL CORRELATION ROOF MATRIX (HOW vs HOW)
    # =========================================================================
    ws2 = wb.add_worksheet("2_Technical_Correlation_Roof")
    ws2.set_column(0, 0, 12)
    ws2.set_column(1, 1, 34)
    ws2.set_column(2, 2 + num_hows - 1, 12)
    ws2.set_row(0, 28)
    ws2.set_row(1, 20)
    ws2.merge_range(0, 0, 0, 1 + num_hows, "HOUSE OF QUALITY ROOF — TECHNICAL CORRELATION MATRIX (HOWs vs HOWs)", f_title)
    ws2.merge_range(1, 0, 1, 1 + num_hows, "Legend:   ++ = Strong Positive Synergy   |   + = Positive Support   |   - = Engineering Trade-Off   |   · = Independent", f_sub)

    corr_lookup = {}
    for item in HOQ_ROOF_CORRELATIONS:
        a, b = item["pair"]
        corr_lookup[(a, b)] = item["corr"]
        corr_lookup[(b, a)] = item["corr"]

    ws2.set_row(3, 30)
    ws2.write(3, 0, "HOW ID", f_how_hdr)
    ws2.write(3, 1, "Engineering Metric", f_how_hdr)
    for idx, h in enumerate(HOW_METRICS):
        ws2.write(3, 2 + idx, f"{h['how_id']}\n{h['short_name']}", f_how_hdr)

    for i, hi in enumerate(HOW_METRICS):
        r = 4 + i
        ws2.set_row(r, 24)
        ws2.write(r, 0, hi["how_id"], f_bold)
        ws2.write(r, 1, hi["metric_name"], f_cell)
        for j, hj in enumerate(HOW_METRICS):
            c = 2 + j
            if i == j:
                ws2.write(r, c, "■", f_roof_diag)
            else:
                sym = corr_lookup.get((hi["how_id"], hj["how_id"]), "·")
                fmt = f_roof_pp if sym == "++" else (f_roof_p if sym == "+" else (f_roof_neg if sym == "-" else f_rel0))
                ws2.write(r, c, sym, fmt)

    note_start = 4 + num_hows + 2
    ws2.set_row(note_start, 24)
    ws2.merge_range(note_start, 0, note_start, 2, "Metric Interaction Pair", f_what_hdr)
    ws2.write(note_start, 3, "Correlation", f_what_hdr)
    ws2.merge_range(note_start, 4, note_start, 1 + num_hows, "Engineering Synergy / Trade-Off Explanation", f_what_hdr)
    for idx, item in enumerate(HOQ_ROOF_CORRELATIONS):
        rr = note_start + 1 + idx
        ws2.set_row(rr, 22)
        ws2.merge_range(rr, 0, rr, 2, f"{item['pair'][0]}  ↔  {item['pair'][1]}", f_bold)
        sym = item["corr"]
        ws2.write(rr, 3, sym, f_roof_pp if sym == "++" else (f_roof_p if sym == "+" else f_roof_neg))
        ws2.merge_range(rr, 4, rr, 1 + num_hows, item["note"], f_cell)

    # =========================================================================
    # SHEET 3: MARKET & FEATURE-BASED COMPETITOR BENCHMARK + CHART
    # =========================================================================
    ws3 = wb.add_worksheet("3_Market_Competitor_Benchmark")
    ws3.freeze_panes(4, 3)
    ws3.set_column(0, 0, 20)
    ws3.set_column(1, 1, 44)
    ws3.set_column(2, 2, 14)
    ws3.set_column(3, 3 + len(COMPETITOR_PLATFORMS) - 1, 16)

    ws3.set_row(0, 28)
    ws3.set_row(1, 20)
    last_c3 = 2 + len(COMPETITOR_PLATFORMS)
    ws3.merge_range(0, 0, 0, last_c3, "MARKET & FEATURE COMPETITOR BENCHMARK — OUR TQM 3D IMS v2.0 vs ERPNEXT, ODOO, ZOHO, SAP B1 & EXCEL", f_title)
    ws3.merge_range(1, 0, 1, last_c3, "Feature Rating Scale:  5 = Best-in-Class Native   |   4 = Strong   |   3 = Basic / Plugin Needed   |   2 = Weak   |   1 = Missing", f_sub)

    ws3.set_row(3, 32)
    ws3.write(3, 0, "Capability Domain", f_comp_hdr)
    ws3.write(3, 1, "Enterprise & Market Feature Dimension", f_comp_hdr)
    ws3.write(3, 2, "Market Weight (1-5)", f_what_hdr)
    for idx, comp in enumerate(COMPETITOR_PLATFORMS):
        ws3.write(3, 3 + idx, comp["label"], f_comp_hdr)

    for f_idx, feat in enumerate(MARKET_FEATURE_BENCHMARK):
        r = 4 + f_idx
        ws3.set_row(r, 25)
        ws3.write(r, 0, feat["category"], f_bold)
        ws3.write(r, 1, feat["feature"], f_cell)
        ws3.write_number(r, 2, feat["weight"], f_imp)
        for c_idx, comp in enumerate(COMPETITOR_PLATFORMS):
            sc = feat["scores"].get(comp["key"], 0)
            ws3.write_number(r, 3 + c_idx, sc, f_comp_our if c_idx == 0 else f_center)

    f_end = 4 + len(MARKET_FEATURE_BENCHMARK)
    ws3.set_row(f_end, 26)
    ws3.set_row(f_end + 1, 24)
    ws3.set_row(f_end + 2, 26)
    ws3.merge_range(f_end, 0, f_end, 1, "WEIGHTED FEATURE SCORE = SUMPRODUCT(Weight, Platform Rating)", f_what_hdr)
    ws3.write_formula(f_end, 2, f"=SUM(C5:C{f_end})", f_score)
    ws3.merge_range(f_end + 1, 0, f_end + 1, 2, "FEATURE COVERAGE INDEX (%)", f_what_hdr)
    ws3.merge_range(f_end + 2, 0, f_end + 2, 2, "COMPETITIVE MARKET RANK", f_what_hdr)

    for c_idx in range(len(COMPETITOR_PLATFORMS)):
        c = 3 + c_idx
        cl = xlsxwriter.utility.xl_col_to_name(c)
        ws3.write_formula(f_end, c, f"=SUMPRODUCT($C$5:$C${f_end},{cl}5:{cl}{f_end})", f_score)
        ws3.write_formula(f_end + 1, c, f"={cl}{f_end+1}/($C${f_end+1}*5)", f_pct)
        ws3.write_formula(f_end + 2, c, f"=RANK({cl}{f_end+1},$D${f_end+1}:$I${f_end+1})", f_rank)

    # Add Native Excel Bar/Column Chart comparing the 6 Market Platforms
    chart = wb.add_chart({"type": "column"})
    chart.add_series({
        "name": "Feature Coverage Index (%)",
        "categories": ["3_Market_Competitor_Benchmark", 3, 3, 3, last_c3],
        "values": ["3_Market_Competitor_Benchmark", f_end + 1, 3, f_end + 1, last_c3],
        "fill": {"color": "#4F46E5"},
        "data_labels": {"value": True, "num_format": "0.0%"},
    })
    chart.set_title({"name": "Market Competitor Benchmark — Feature Coverage Index (%)"})
    chart.set_y_axis({"min": 0, "max": 1.05, "num_format": "0%"})
    chart.set_size({"width": 760, "height": 320})
    ws3.insert_chart(f_end + 4, 1, chart)

    # =========================================================================
    # SHEET 4: RATINGS-DRIVEN TECHNICAL PRIORITY RANKING + CHART
    # =========================================================================
    ws4 = wb.add_worksheet("4_Ratings_Driven_Priorities")
    ws4.set_column(0, 0, 10)
    ws4.set_column(1, 1, 12)
    ws4.set_column(2, 2, 42)
    ws4.set_column(3, 3, 16)
    ws4.set_column(4, 4, 20)
    ws4.set_column(5, 5, 18)
    ws4.set_column(6, 6, 18)

    ws4.set_row(0, 28)
    ws4.set_row(1, 20)
    ws4.merge_range("A1:G1", "RATINGS-DRIVEN QFD ENGINEERING PRIORITY LEADERBOARD (SORTED BY IMPORTANCE SCORE)", f_title)
    ws4.merge_range("A2:G2", "Derived from 24 Stakeholder VoC Importance Ratings (1-5) × QFD Relationship Weights (9 / 3 / 1)", f_sub)

    hdr4 = ["Rank", "HOW ID", "Engineering Design Metric (HOW)", "Direction", "Target Spec", "Absolute Score", "Relative Weight (%)"]
    ws4.set_row(3, 28)
    for col, h in enumerate(hdr4):
        ws4.write(3, col, h, f_how_hdr)

    sorted_hows = sorted(hoq["hows"], key=lambda x: x["priority_rank"])
    for idx, h in enumerate(sorted_hows):
        r = 4 + idx
        ws4.set_row(r, 24)
        ws4.write_number(r, 0, h["priority_rank"], f_rank)
        ws4.write(r, 1, h["how_id"], f_bold)
        ws4.write(r, 2, h["metric_name"], f_cell)
        ws4.write(r, 3, h["direction"], f_center)
        ws4.write(r, 4, h["target"], f_center)
        ws4.write_number(r, 5, h["absolute_importance"], f_score)
        ws4.write_number(r, 6, h["relative_importance_pct"] / 100.0, f_pct)

    chart4 = wb.add_chart({"type": "bar"})
    chart4.add_series({
        "name": "QFD Absolute Technical Importance Score",
        "categories": ["4_Ratings_Driven_Priorities", 4, 2, 3 + len(sorted_hows), 2],
        "values": ["4_Ratings_Driven_Priorities", 4, 5, 3 + len(sorted_hows), 5],
        "fill": {"color": "#059669"},
        "data_labels": {"value": True},
    })
    chart4.set_title({"name": "Engineering Metrics Ranked by VoC Rating Impact"})
    chart4.set_size({"width": 760, "height": 360})
    ws4.insert_chart(4 + len(sorted_hows) + 2, 1, chart4)

    wb.close()
    return out
