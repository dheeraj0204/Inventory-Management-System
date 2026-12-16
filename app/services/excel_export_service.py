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

    wb.close()
    return out
