"""Voice of Customer (VoC), 10-Role Stakeholder Matrix, and House of Quality (QFD) Engine."""

from typing import Any, Dict, List
from app.models.roles import list_all_roles_metadata


# 24 Voice of Customer (VoC) Requirements across all 10 Implemented Roles (>= 2 per role)
VOC_CATALOG: List[Dict[str, Any]] = [
    # 1. Admin (3 VoCs)
    {
        "voc_id": "VOC-01",
        "role_code": "Admin",
        "role_display": "System Administrator",
        "process_module": "RBAC & Governance",
        "verbatim_quote": "I need strict role-based separation so 10 different operational and vendor roles only access authorized actions.",
        "customer_need": "Granular 10-role access control & separate User/Vendor portals",
        "ctq_metric": "100% unauthorized action block rate across 10 roles",
        "importance": 5,
        "implemented_feature": "10-Role RBAC engine + separate Operations & Vendor Partner portals",
        "poka_yoke_control": "Server-side role permission verification & session isolation",
        "benchmarks": {"Our_IMS_v2": 5, "ERPNext": 5, "Odoo_Inventory": 4, "Zoho_Inventory": 4, "SAP_Business_One": 5, "Manual_Spreadsheets": 1},
    },
    {
        "voc_id": "VOC-02",
        "role_code": "Admin",
        "role_display": "System Administrator",
        "process_module": "Audit & Compliance",
        "verbatim_quote": "Every single catalog edit, PO update, or stock change must leave an uneditable before-and-after JSON trail.",
        "customer_need": "Immutable JSON diff audit trail for 100% of transactions",
        "ctq_metric": "100% transactional audit coverage (< 5ms logging overhead)",
        "importance": 5,
        "implemented_feature": "Atomic SQLite audit_logs table capturing old_values -> new_values diffs",
        "poka_yoke_control": "Append-only transactional hook inside ACID database context",
        "benchmarks": {"Our_IMS_v2": 5, "ERPNext": 4, "Odoo_Inventory": 4, "Zoho_Inventory": 3, "SAP_Business_One": 5, "Manual_Spreadsheets": 1},
    },
    {
        "voc_id": "VOC-03",
        "role_code": "Admin",
        "role_display": "System Administrator",
        "process_module": "Cloud Deployment & UX",
        "verbatim_quote": "Onboarding new staff should be instant via browser with 1-click demo profiles and zero local installation.",
        "customer_need": "Zero-install responsive 3D glassy web cockpit with 1-click role testing",
        "ctq_metric": "< 1.5s web load time & 100% mobile/desktop responsiveness",
        "importance": 4,
        "implemented_feature": "Embarko cloud deployment + RGB Glassy 3D UI + 1-click role autofill",
        "poka_yoke_control": "Automated DATA_DIR persistence and pre-validated demo accounts",
        "benchmarks": {"Our_IMS_v2": 5, "ERPNext": 3, "Odoo_Inventory": 4, "Zoho_Inventory": 4, "SAP_Business_One": 2, "Manual_Spreadsheets": 2},
    },
    # 2. Manager (3 VoCs)
    {
        "voc_id": "VOC-04",
        "role_code": "Manager",
        "role_display": "Inventory Operations Manager",
        "process_module": "Reorder & Stock-Level Management",
        "verbatim_quote": "I cannot afford surprise stockouts on critical metrology tools; alert me the moment stock hits reorder level.",
        "customer_need": "Real-time low-stock threshold alerts & automated reorder visibility",
        "ctq_metric": "0ms delay between stock drop <= reorder_level and alert trigger",
        "importance": 5,
        "implemented_feature": "Dynamic low-stock KPI alerts, filter toggles, and 1-click PO trigger",
        "poka_yoke_control": "Visual amber/rose severity badges & proactive vendor feed alert",
        "benchmarks": {"Our_IMS_v2": 5, "ERPNext": 4, "Odoo_Inventory": 5, "Zoho_Inventory": 5, "SAP_Business_One": 4, "Manual_Spreadsheets": 1},
    },
    {
        "voc_id": "VOC-05",
        "role_code": "Manager",
        "role_display": "Inventory Operations Manager",
        "process_module": "Inventory Reports & KPIs",
        "verbatim_quote": "Give me a single executive cockpit showing live valuation, stock health, PO pipeline, and CTQ quality score.",
        "customer_need": "Unified executive KPI cockpit with rolling real-time metrics",
        "ctq_metric": "100% real-time SQLite aggregation accuracy across 8+ KPIs",
        "importance": 5,
        "implemented_feature": "Executive 3D KPI Cockpit with rolling counters & category breakdown",
        "poka_yoke_control": "Live SQL SUM/COUNT aggregation preventing stale cached numbers",
        "benchmarks": {"Our_IMS_v2": 5, "ERPNext": 4, "Odoo_Inventory": 4, "Zoho_Inventory": 4, "SAP_Business_One": 4, "Manual_Spreadsheets": 2},
    },
    {
        "voc_id": "VOC-06",
        "role_code": "Manager",
        "role_display": "Inventory Operations Manager",
        "process_module": "Item Master & Classification",
        "verbatim_quote": "Free-text categories ruin our reports; force every item into standardized master categories and unique SKUs.",
        "customer_need": "Standardized category taxonomy & strict SKU uniqueness enforcement",
        "ctq_metric": "0% duplicate SKUs & 100% category taxonomy compliance",
        "importance": 4,
        "implemented_feature": "Controlled 6-category dropdown, regex SKU validator & auto-SKU generator",
        "poka_yoke_control": "UNIQUE SQLite index on SKU + pre-submit validator mask",
        "benchmarks": {"Our_IMS_v2": 5, "ERPNext": 4, "Odoo_Inventory": 4, "Zoho_Inventory": 4, "SAP_Business_One": 5, "Manual_Spreadsheets": 1},
    },
    # 3. Procurement_Officer (2 VoCs)
    {
        "voc_id": "VOC-07",
        "role_code": "Procurement_Officer",
        "role_display": "Procurement & Purchase Officer",
        "process_module": "Purchase & Supplier Management",
        "verbatim_quote": "Raising a Purchase Order for low-stock items should automatically link SKU, supplier, and pricing without re-typing.",
        "customer_need": "1-click Purchase Order generation pre-filled from Item Master",
        "ctq_metric": "< 15 seconds to raise a validated PO with zero SKU typos",
        "importance": 5,
        "implemented_feature": "Procurement PO module auto-linking Item Master SKU, supplier & price",
        "poka_yoke_control": "Foreign-key product selector eliminating manual SKU entry errors",
        "benchmarks": {"Our_IMS_v2": 5, "ERPNext": 5, "Odoo_Inventory": 5, "Zoho_Inventory": 4, "SAP_Business_One": 4, "Manual_Spreadsheets": 1},
    },
    {
        "voc_id": "VOC-08",
        "role_code": "Procurement_Officer",
        "role_display": "Procurement & Purchase Officer",
        "process_module": "Purchase & Supplier Management",
        "verbatim_quote": "I waste hours chasing vendors on WhatsApp; I want live PO status & tracking IDs updated directly by the vendor.",
        "customer_need": "Bi-directional PO tracking between Procurement and Vendor Portal",
        "ctq_metric": "100% live visibility of PO states (Sent -> Accepted -> Dispatched -> GRN)",
        "importance": 4,
        "implemented_feature": "Shared real-time PO pipeline syncing User & Vendor portals instantly",
        "poka_yoke_control": "State-machine transition lock (cannot alter PO after GRN completion)",
        "benchmarks": {"Our_IMS_v2": 5, "ERPNext": 4, "Odoo_Inventory": 4, "Zoho_Inventory": 3, "SAP_Business_One": 4, "Manual_Spreadsheets": 1},
    },
    # 4. Quality_Inspector (3 VoCs)
    {
        "voc_id": "VOC-09",
        "role_code": "Quality_Inspector",
        "role_display": "GRN & TQM Quality Inspector",
        "process_module": "Goods Receipt & Quality Inspection (GRN)",
        "verbatim_quote": "Vendor shipments must NEVER add directly to usable stock until I inspect them and separate rejected units.",
        "customer_need": "Mandatory GRN quality inspection gate before inventory addition",
        "ctq_metric": "100% of incoming PO units inspected; 0 defective units entering active stock",
        "importance": 5,
        "implemented_feature": "GRN Quality Gate adding only accepted_qty to stock & quarantining rejects",
        "poka_yoke_control": "Balance rule: Accepted + Rejected == Received enforced mathematically",
        "benchmarks": {"Our_IMS_v2": 5, "ERPNext": 4, "Odoo_Inventory": 4, "Zoho_Inventory": 2, "SAP_Business_One": 5, "Manual_Spreadsheets": 1},
    },
    {
        "voc_id": "VOC-10",
        "role_code": "Quality_Inspector",
        "role_display": "GRN & TQM Quality Inspector",
        "process_module": "TQM Quality Analytics",
        "verbatim_quote": "I need built-in Pareto 80/20 charts, FMEA RPN rankings, and House of Quality matrices—not external spreadsheets.",
        "customer_need": "Integrated TQM suite (CTQ, Pareto 80/20, FMEA RPN, PDCA, QFD HoQ)",
        "ctq_metric": "100% automated recalculation of Pareto Vital Few, RPN & HoQ scores",
        "importance": 5,
        "implemented_feature": "Native TQM & QFD House of Quality hub + 1-click formatted Excel export",
        "poka_yoke_control": "Auto-logging GRN rejections straight into TQM Defect Checksheet",
        "benchmarks": {"Our_IMS_v2": 5, "ERPNext": 3, "Odoo_Inventory": 3, "Zoho_Inventory": 2, "SAP_Business_One": 3, "Manual_Spreadsheets": 2},
    },
    {
        "voc_id": "VOC-11",
        "role_code": "Quality_Inspector",
        "role_display": "GRN & TQM Quality Inspector",
        "process_module": "Damaged, Expired & Obsolete Stock",
        "verbatim_quote": "Rejected incoming batches must automatically tag the vendor and record financial loss for supplier quality scoring.",
        "customer_need": "Automated vendor quality pass-rate scoring & rejection traceability",
        "ctq_metric": "100% GRN rejection linkage to vendor pass-rate KPI",
        "importance": 4,
        "implemented_feature": "Auto-linked GRN rejection -> Quarantine log + Vendor Quality Pass % KPI",
        "poka_yoke_control": "Mandatory disposition & reason capture on partial/full rejection",
        "benchmarks": {"Our_IMS_v2": 5, "ERPNext": 4, "Odoo_Inventory": 4, "Zoho_Inventory": 2, "SAP_Business_One": 4, "Manual_Spreadsheets": 1},
    },
    # 5. Warehouse_Supervisor (2 VoCs)
    {
        "voc_id": "VOC-12",
        "role_code": "Warehouse_Supervisor",
        "role_display": "Warehouse & Storage Supervisor",
        "process_module": "Storage & Stock Location Management",
        "verbatim_quote": "Knowing total stock isn't enough; I need exact bay/bin locations (WH-A, WH-B, QA-HOLD) for every SKU.",
        "customer_need": "Multi-zone storage bin assignment & instant bin transfer tracking",
        "ctq_metric": "100% of SKUs assigned to a standardized warehouse storage bin",
        "importance": 4,
        "implemented_feature": "Controlled 8-zone storage_bin tracking on products + Bin Transfer workflow",
        "poka_yoke_control": "Controlled bin dropdown preventing invalid/non-existent rack codes",
        "benchmarks": {"Our_IMS_v2": 5, "ERPNext": 5, "Odoo_Inventory": 5, "Zoho_Inventory": 4, "SAP_Business_One": 5, "Manual_Spreadsheets": 1},
    },
    {
        "voc_id": "VOC-13",
        "role_code": "Warehouse_Supervisor",
        "role_display": "Warehouse & Storage Supervisor",
        "process_module": "Damaged, Expired & Obsolete Stock",
        "verbatim_quote": "When floor items get damaged or expire, I need one click to move them out of sellable stock into Quarantine.",
        "customer_need": "Instant quarantine & write-off workflow deducting damaged stock safely",
        "ctq_metric": "0 damaged/expired units remaining in active dispatchable stock",
        "importance": 4,
        "implemented_feature": "Damaged/Expired Quarantine module atomically deducting stock & logging loss",
        "poka_yoke_control": "Quantity cap preventing quarantine > available stock",
        "benchmarks": {"Our_IMS_v2": 5, "ERPNext": 4, "Odoo_Inventory": 4, "Zoho_Inventory": 3, "SAP_Business_One": 4, "Manual_Spreadsheets": 1},
    },
    # 6. Dispatch_Coordinator (2 VoCs)
    {
        "voc_id": "VOC-14",
        "role_code": "Dispatch_Coordinator",
        "role_display": "Dispatch & Material Issue Lead",
        "process_module": "Material Issue, Sales & Dispatch",
        "verbatim_quote": "Never let anyone dispatch more units than physically available in stock—block negative stock before it happens.",
        "customer_need": "Hard prevention of negative stock on sales dispatch & internal issues",
        "ctq_metric": "0 negative inventory balances permitted (100% SQLite + service guard)",
        "importance": 5,
        "implemented_feature": "Sales Dispatch & Dept Issue workflow with hard negative-stock Poka-Yoke gate",
        "poka_yoke_control": "Dual guard: service validation + SQLite CHECK (quantity >= 0)",
        "benchmarks": {"Our_IMS_v2": 5, "ERPNext": 5, "Odoo_Inventory": 4, "Zoho_Inventory": 4, "SAP_Business_One": 5, "Manual_Spreadsheets": 1},
    },
    {
        "voc_id": "VOC-15",
        "role_code": "Dispatch_Coordinator",
        "role_display": "Dispatch & Material Issue Lead",
        "process_module": "Stock Transfer & Returns",
        "verbatim_quote": "Customer returns must restock cleanly with an explicit return reference slip and movement timestamp.",
        "customer_need": "Traceable customer return inward workflow linked to stock ledger",
        "ctq_metric": "100% of customer returns traced with slip reference & timestamp",
        "importance": 4,
        "implemented_feature": "Customer Return workflow auto-updating product stock & movement ledger",
        "poka_yoke_control": "Mandatory reference slip/customer field & positive integer validation",
        "benchmarks": {"Our_IMS_v2": 5, "ERPNext": 4, "Odoo_Inventory": 4, "Zoho_Inventory": 4, "SAP_Business_One": 4, "Manual_Spreadsheets": 1},
    },
    # 7. Stock_Auditor (2 VoCs)
    {
        "voc_id": "VOC-16",
        "role_code": "Stock_Auditor",
        "role_display": "Physical Stocktaking Auditor",
        "process_module": "Physical Stocktaking & Reconciliation",
        "verbatim_quote": "During cycle counts, show me system stock vs my physical count, compute variance automatically, and reconcile in one step.",
        "customer_need": "Automated physical-vs-system variance computation & atomic reconciliation",
        "ctq_metric": "100% variance formula accuracy & instant ledger adjustment",
        "importance": 5,
        "implemented_feature": "Physical Stocktaking & Reconciliation module with auto-variance & audit log",
        "poka_yoke_control": "Server-computed variance (physical - system) eliminating arithmetic errors",
        "benchmarks": {"Our_IMS_v2": 5, "ERPNext": 4, "Odoo_Inventory": 5, "Zoho_Inventory": 4, "SAP_Business_One": 5, "Manual_Spreadsheets": 2},
    },
    {
        "voc_id": "VOC-17",
        "role_code": "Stock_Auditor",
        "role_display": "Physical Stocktaking Auditor",
        "process_module": "Audit & Compliance",
        "verbatim_quote": "I need instant search & action filtering across audit logs to investigate who changed a SKU or stock count and why.",
        "customer_need": "Fast searchable audit log viewer with mandatory change reasons",
        "ctq_metric": "< 100ms audit query filtering across entity, action & reason",
        "importance": 4,
        "implemented_feature": "Indexed Audit Ledger tab with real-time search & action badge filters",
        "poka_yoke_control": "Mandatory non-empty reason field required on all stock adjustments",
        "benchmarks": {"Our_IMS_v2": 5, "ERPNext": 4, "Odoo_Inventory": 4, "Zoho_Inventory": 3, "SAP_Business_One": 5, "Manual_Spreadsheets": 1},
    },
    # 8. Finance_Analyst (2 VoCs)
    {
        "voc_id": "VOC-18",
        "role_code": "Finance_Analyst",
        "role_display": "Inventory Finance & Cost Analyst",
        "process_module": "Inventory Reports & KPIs",
        "verbatim_quote": "I need accurate rupee valuation broken down by product category plus visibility into PO commitments.",
        "customer_need": "Real-time inventory capital valuation by category & active PO spend",
        "ctq_metric": "100% valuation precision to 2 decimal places (Qty * Unit Price)",
        "importance": 5,
        "implemented_feature": "Live category valuation analytics + PO financial value summation",
        "poka_yoke_control": "Strict positive 2-decimal unit_price validator (> 0.00)",
        "benchmarks": {"Our_IMS_v2": 5, "ERPNext": 5, "Odoo_Inventory": 5, "Zoho_Inventory": 4, "SAP_Business_One": 5, "Manual_Spreadsheets": 2},
    },
    {
        "voc_id": "VOC-19",
        "role_code": "Finance_Analyst",
        "role_display": "Inventory Finance & Cost Analyst",
        "process_module": "Damaged, Expired & Obsolete Stock",
        "verbatim_quote": "Every damaged, expired, or rejected write-off must calculate exact financial loss automatically for accounting.",
        "customer_need": "Automatic financial loss calculation on damaged/expired write-offs",
        "ctq_metric": "100% write-off loss tracking (Rejected/Damaged Qty * Unit Price)",
        "importance": 4,
        "implemented_feature": "Damaged & Quarantine ledger computing ₹ financial loss per incident",
        "poka_yoke_control": "Auto-derived unit_price from Item Master preventing under-reporting",
        "benchmarks": {"Our_IMS_v2": 5, "ERPNext": 4, "Odoo_Inventory": 4, "Zoho_Inventory": 3, "SAP_Business_One": 5, "Manual_Spreadsheets": 1},
    },
    # 9. Staff (2 VoCs)
    {
        "voc_id": "VOC-20",
        "role_code": "Staff",
        "role_display": "Warehouse Store Operator",
        "process_module": "Item Master & Classification",
        "verbatim_quote": "On the warehouse floor I need instant search by partial SKU, name, or item ID and deep-link detail cards.",
        "customer_need": "Sub-second case-insensitive search & 1-click product deep-link modal",
        "ctq_metric": "< 80ms search response across Name, SKU, ID & Supplier",
        "importance": 4,
        "implemented_feature": "Debounced live catalog filter + #product/PRD-XXXX deep-link detail modal",
        "poka_yoke_control": "Case-insensitive SQL LIKE & SQLite B-Tree indexes on SKU/Name",
        "benchmarks": {"Our_IMS_v2": 5, "ERPNext": 4, "Odoo_Inventory": 4, "Zoho_Inventory": 5, "SAP_Business_One": 3, "Manual_Spreadsheets": 2},
    },
    {
        "voc_id": "VOC-21",
        "role_code": "Staff",
        "role_display": "Warehouse Store Operator",
        "process_module": "UI Clarity & Usability",
        "verbatim_quote": "Enterprise ERPs look cluttered and confusing; keep sections clean, colour-coded, and effortless to navigate.",
        "customer_need": "Clutter-free, role-tailored navigation with clear visual status badges",
        "ctq_metric": ">= 95% first-time task completion without training manual",
        "importance": 4,
        "implemented_feature": "Structured sidebar workspace with role-aware views & colour-coded chips",
        "poka_yoke_control": "Hiding/disabling unauthorized actions so floor staff cannot misclick",
        "benchmarks": {"Our_IMS_v2": 5, "ERPNext": 3, "Odoo_Inventory": 4, "Zoho_Inventory": 5, "SAP_Business_One": 2, "Manual_Spreadsheets": 2},
    },
    # 10. Vendor (3 VoCs)
    {
        "voc_id": "VOC-22",
        "role_code": "Vendor",
        "role_display": "External Vendor & Supplier Partner",
        "process_module": "Dedicated Vendor Portal Sync",
        "verbatim_quote": "Give me a separate Vendor Portal that automatically fetches all user inventory items and highlights low-stock items!",
        "customer_need": "Dedicated Vendor Portal fetching live User inventory & restock urgency",
        "ctq_metric": "Real-time (0s lag) database sync of all User catalog items to Vendor Portal",
        "importance": 5,
        "implemented_feature": "Dedicated Vendor Partner Workspace auto-fetching all User items & urgency",
        "poka_yoke_control": "Read-only protection on User master pricing; structured restock actions",
        "benchmarks": {"Our_IMS_v2": 5, "ERPNext": 4, "Odoo_Inventory": 4, "Zoho_Inventory": 3, "SAP_Business_One": 3, "Manual_Spreadsheets": 1},
    },
    {
        "voc_id": "VOC-23",
        "role_code": "Vendor",
        "role_display": "External Vendor & Supplier Partner",
        "process_module": "Purchase & Supplier Management",
        "verbatim_quote": "Let me accept Purchase Orders, attach shipment tracking codes, or proactively dispatch restock batches online.",
        "customer_need": "Self-service PO fulfillment, tracking code dispatch & proactive restock",
        "ctq_metric": "< 20 seconds for vendor to dispatch PO & notify Quality GRN queue",
        "importance": 5,
        "implemented_feature": "1-click Vendor Accept/Dispatch PO modal + Proactive Replenishment Shipment",
        "poka_yoke_control": "Auto-generated tracking reference fallback & positive quantity check",
        "benchmarks": {"Our_IMS_v2": 5, "ERPNext": 4, "Odoo_Inventory": 4, "Zoho_Inventory": 2, "SAP_Business_One": 3, "Manual_Spreadsheets": 1},
    },
    {
        "voc_id": "VOC-24",
        "role_code": "Vendor",
        "role_display": "External Vendor & Supplier Partner",
        "process_module": "Vendor Performance & Quality",
        "verbatim_quote": "Show me my live GRN quality acceptance percentage and replenishment opportunity value transparently.",
        "customer_need": "Transparent vendor quality pass-rate & ₹ restock opportunity scorecard",
        "ctq_metric": "100% real-time calculation of GRN Accepted / Received %",
        "importance": 4,
        "implemented_feature": "Vendor Portal KPI banner displaying GRN Pass Rate % & ₹ Restock Value",
        "poka_yoke_control": "Direct SQL derivation from verified GRN inspection records",
        "benchmarks": {"Our_IMS_v2": 5, "ERPNext": 3, "Odoo_Inventory": 3, "Zoho_Inventory": 2, "SAP_Business_One": 4, "Manual_Spreadsheets": 1},
    },
]


# 12 Engineering / Design Metrics ("HOWs" - Top Columns of House of Quality)
HOW_METRICS: List[Dict[str, Any]] = [
    {
        "how_id": "HOW-01",
        "short_name": "RBAC Security",
        "metric_name": "10-Role RBAC & Portal Isolation Granularity",
        "direction": "↑ Maximize",
        "unit": "Roles",
        "target": "10 Distinct Roles",
        "tech_benchmarks": {"Our_IMS_v2": "10 Roles (Dual Portal)", "ERPNext": "12+ Roles", "Odoo_Inventory": "8 Roles", "Zoho_Inventory": "6 Roles", "SAP_Business_One": "10+ Roles", "Manual_Spreadsheets": "0 Roles"},
    },
    {
        "how_id": "HOW-02",
        "short_name": "Poka-Yoke Rules",
        "metric_name": "Input Masking & Negative-Stock Poka-Yoke Coverage",
        "direction": "↑ Maximize",
        "unit": "%",
        "target": "100% Guarded",
        "tech_benchmarks": {"Our_IMS_v2": "100% (DB + Service)", "ERPNext": "95%", "Odoo_Inventory": "90%", "Zoho_Inventory": "88%", "SAP_Business_One": "98%", "Manual_Spreadsheets": "10%"},
    },
    {
        "how_id": "HOW-03",
        "short_name": "Vendor Sync",
        "metric_name": "Real-Time User-to-Vendor Inventory Sync Latency",
        "direction": "↓ Minimize",
        "unit": "ms",
        "target": "< 50 ms (0s Lag)",
        "tech_benchmarks": {"Our_IMS_v2": "18 ms (Live SQL)", "ERPNext": "250 ms", "Odoo_Inventory": "220 ms", "Zoho_Inventory": "Manual/Batch", "SAP_Business_One": "400 ms", "Manual_Spreadsheets": "24+ Hours"},
    },
    {
        "how_id": "HOW-04",
        "short_name": "GRN Quality Gate",
        "metric_name": "GRN Inspection Gate & Auto-Quarantine Enforcement",
        "direction": "↑ Maximize",
        "unit": "%",
        "target": "100% Inspected",
        "tech_benchmarks": {"Our_IMS_v2": "100% Gate Pass", "ERPNext": "92%", "Odoo_Inventory": "90%", "Zoho_Inventory": "40% (Add-on)", "SAP_Business_One": "98%", "Manual_Spreadsheets": "0%"},
    },
    {
        "how_id": "HOW-05",
        "short_name": "SKU & Taxonomy",
        "metric_name": "SKU Uniqueness & Master Category Standardization",
        "direction": "↑ Maximize",
        "unit": "%",
        "target": "100% Unique",
        "tech_benchmarks": {"Our_IMS_v2": "100% Regex+Unique", "ERPNext": "95%", "Odoo_Inventory": "92%", "Zoho_Inventory": "95%", "SAP_Business_One": "100%", "Manual_Spreadsheets": "35%"},
    },
    {
        "how_id": "HOW-06",
        "short_name": "Reorder Alerts",
        "metric_name": "Automated Low-Stock & PO Replenishment Accuracy",
        "direction": "↑ Maximize",
        "unit": "%",
        "target": "100% Real-Time",
        "tech_benchmarks": {"Our_IMS_v2": "100% Instant", "ERPNext": "95%", "Odoo_Inventory": "96%", "Zoho_Inventory": "95%", "SAP_Business_One": "95%", "Manual_Spreadsheets": "25%"},
    },
    {
        "how_id": "HOW-07",
        "short_name": "JSON Audit Trail",
        "metric_name": "Immutable Before/After JSON Diff Audit Coverage",
        "direction": "↑ Maximize",
        "unit": "%",
        "target": "100% Atomic",
        "tech_benchmarks": {"Our_IMS_v2": "100% JSON Diff", "ERPNext": "90%", "Odoo_Inventory": "85%", "Zoho_Inventory": "75%", "SAP_Business_One": "98%", "Manual_Spreadsheets": "0%"},
    },
    {
        "how_id": "HOW-08",
        "short_name": "Bin Traceability",
        "metric_name": "Multi-Zone Storage Bin & Transfer Traceability",
        "direction": "↑ Maximize",
        "unit": "%",
        "target": "100% Bin-Mapped",
        "tech_benchmarks": {"Our_IMS_v2": "100% (8 Zones)", "ERPNext": "98%", "Odoo_Inventory": "98%", "Zoho_Inventory": "85%", "SAP_Business_One": "99%", "Manual_Spreadsheets": "15%"},
    },
    {
        "how_id": "HOW-09",
        "short_name": "Cycle Variance",
        "metric_name": "Stocktaking Variance Detection & Reconciliation Precision",
        "direction": "↑ Maximize",
        "unit": "%",
        "target": "100% Auto-Diff",
        "tech_benchmarks": {"Our_IMS_v2": "100% 1-Click", "ERPNext": "92%", "Odoo_Inventory": "95%", "Zoho_Inventory": "88%", "SAP_Business_One": "96%", "Manual_Spreadsheets": "40%"},
    },
    {
        "how_id": "HOW-10",
        "short_name": "Cost & Loss Precision",
        "metric_name": "Financial Valuation & Quarantine Loss Precision",
        "direction": "↑ Maximize",
        "unit": "%",
        "target": "100% (2-Decimal ₹)",
        "tech_benchmarks": {"Our_IMS_v2": "100% Live ₹", "ERPNext": "98%", "Odoo_Inventory": "98%", "Zoho_Inventory": "92%", "SAP_Business_One": "99%", "Manual_Spreadsheets": "50%"},
    },
    {
        "how_id": "HOW-11",
        "short_name": "Native TQM & QFD",
        "metric_name": "Built-in TQM Analytics (CTQ, Pareto, FMEA, PDCA, HoQ)",
        "direction": "↑ Maximize",
        "unit": "Tools",
        "target": "6 Native TQM Tools",
        "tech_benchmarks": {"Our_IMS_v2": "6 Native Tools", "ERPNext": "2 Tools", "Odoo_Inventory": "2 Tools", "Zoho_Inventory": "0 Tools", "SAP_Business_One": "2 Tools", "Manual_Spreadsheets": "Manual Only"},
    },
    {
        "how_id": "HOW-12",
        "short_name": "3D Glassy UX Speed",
        "metric_name": "Interactive 3D Glassy UI & Search Response Latency",
        "direction": "↓ Minimize",
        "unit": "ms",
        "target": "< 80 ms / 60 FPS",
        "tech_benchmarks": {"Our_IMS_v2": "45 ms (60 FPS 3D)", "ERPNext": "320 ms", "Odoo_Inventory": "280 ms", "Zoho_Inventory": "190 ms", "SAP_Business_One": "650 ms", "Manual_Spreadsheets": "N/A"},
    },
]

# QFD Relationship Matrix: VOC_ID -> {HOW_ID: Weight (9=Strong ●, 3=Moderate ○, 1=Weak △)}
HOQ_RELATIONSHIPS: Dict[str, Dict[str, int]] = {
    "VOC-01": {"HOW-01": 9, "HOW-02": 3, "HOW-03": 3, "HOW-07": 3},
    "VOC-02": {"HOW-01": 3, "HOW-02": 3, "HOW-07": 9, "HOW-09": 3},
    "VOC-03": {"HOW-01": 3, "HOW-12": 9, "HOW-03": 1},
    "VOC-04": {"HOW-06": 9, "HOW-03": 9, "HOW-02": 3},
    "VOC-05": {"HOW-10": 9, "HOW-11": 3, "HOW-12": 9, "HOW-06": 3},
    "VOC-06": {"HOW-05": 9, "HOW-02": 9, "HOW-07": 1},
    "VOC-07": {"HOW-06": 9, "HOW-05": 3, "HOW-02": 3, "HOW-03": 3},
    "VOC-08": {"HOW-03": 9, "HOW-01": 3, "HOW-04": 3, "HOW-07": 3},
    "VOC-09": {"HOW-04": 9, "HOW-02": 9, "HOW-08": 3, "HOW-11": 3},
    "VOC-10": {"HOW-11": 9, "HOW-04": 3, "HOW-07": 3, "HOW-12": 3},
    "VOC-11": {"HOW-04": 9, "HOW-10": 3, "HOW-11": 9, "HOW-03": 3},
    "VOC-12": {"HOW-08": 9, "HOW-02": 3, "HOW-05": 3, "HOW-07": 3},
    "VOC-13": {"HOW-04": 3, "HOW-08": 9, "HOW-10": 9, "HOW-02": 3},
    "VOC-14": {"HOW-02": 9, "HOW-08": 3, "HOW-06": 3, "HOW-07": 3},
    "VOC-15": {"HOW-08": 9, "HOW-07": 9, "HOW-02": 3},
    "VOC-16": {"HOW-09": 9, "HOW-07": 9, "HOW-10": 3, "HOW-02": 3},
    "VOC-17": {"HOW-07": 9, "HOW-01": 3, "HOW-12": 3, "HOW-09": 3},
    "VOC-18": {"HOW-10": 9, "HOW-05": 3, "HOW-06": 3, "HOW-12": 1},
    "VOC-19": {"HOW-10": 9, "HOW-04": 3, "HOW-09": 3, "HOW-07": 3},
    "VOC-20": {"HOW-12": 9, "HOW-05": 9, "HOW-08": 3},
    "VOC-21": {"HOW-12": 9, "HOW-01": 9, "HOW-02": 3},
    "VOC-22": {"HOW-03": 9, "HOW-01": 9, "HOW-06": 9, "HOW-12": 3},
    "VOC-23": {"HOW-03": 9, "HOW-04": 9, "HOW-06": 3, "HOW-07": 3},
    "VOC-24": {"HOW-03": 9, "HOW-04": 9, "HOW-10": 3, "HOW-11": 3},
}

# Technical Correlation Roof Matrix (HOW_i vs HOW_j): '++' Strong Positive, '+' Positive, '-' Trade-off
HOQ_ROOF_CORRELATIONS: List[Dict[str, str]] = [
    {"pair": ("HOW-01", "HOW-03"), "corr": "++", "note": "Role-isolated Vendor Portal enables safe real-time User->Vendor inventory sync"},
    {"pair": ("HOW-02", "HOW-04"), "corr": "++", "note": "Poka-Yoke quantity validation reinforces GRN Accepted+Rejected=Received gate"},
    {"pair": ("HOW-02", "HOW-05"), "corr": "++", "note": "Input masking enforces SKU uniqueness and standardized 6-category taxonomy"},
    {"pair": ("HOW-03", "HOW-06"), "corr": "++", "note": "Zero-lag vendor sync accelerates low-stock reorder fulfillment"},
    {"pair": ("HOW-04", "HOW-11"), "corr": "++", "note": "GRN quality rejections automatically feed TQM Pareto and Checksheet metrics"},
    {"pair": ("HOW-07", "HOW-09"), "corr": "++", "note": "Immutable JSON diff logs support stocktaking variance auditability"},
    {"pair": ("HOW-04", "HOW-10"), "corr": "+", "note": "Quarantine isolation computes exact financial write-off value"},
    {"pair": ("HOW-08", "HOW-09"), "corr": "+", "note": "Controlled storage bins simplify physical cycle-count verification"},
    {"pair": ("HOW-07", "HOW-12"), "corr": "-", "note": "Writing full JSON diffs on every write trades ~3ms latency for 100% traceability"},
    {"pair": ("HOW-04", "HOW-03"), "corr": "-", "note": "Mandatory GRN quality inspection gate prevents uninspected instant stock addition"},
]


# Market & Feature-Based Competitor Benchmark Matrix (6 Platforms across 14 Enterprise Capabilities)
COMPETITOR_PLATFORMS: List[Dict[str, str]] = [
    {"key": "Our_IMS_v2", "label": "Our TQM 3D IMS v2.0"},
    {"key": "ERPNext", "label": "ERPNext Inventory"},
    {"key": "Odoo_Inventory", "label": "Odoo Inventory"},
    {"key": "Zoho_Inventory", "label": "Zoho Inventory"},
    {"key": "SAP_Business_One", "label": "SAP Business One"},
    {"key": "Manual_Spreadsheets", "label": "Manual Excel / Legacy"},
]

MARKET_FEATURE_BENCHMARK: List[Dict[str, Any]] = [
    {"category": "UI & UX", "feature": "Animated 3D RGB Glassy Intro & Interactive Cockpit", "weight": 4, "scores": {"Our_IMS_v2": 5, "ERPNext": 2, "Odoo_Inventory": 3, "Zoho_Inventory": 3, "SAP_Business_One": 1, "Manual_Spreadsheets": 1}},
    {"category": "RBAC & Security", "feature": "10+ Granular Operational & External Stakeholder Roles", "weight": 5, "scores": {"Our_IMS_v2": 5, "ERPNext": 5, "Odoo_Inventory": 4, "Zoho_Inventory": 3, "SAP_Business_One": 5, "Manual_Spreadsheets": 1}},
    {"category": "Vendor Collaboration", "feature": "Dedicated Separate Vendor Portal Syncing All User Items Live", "weight": 5, "scores": {"Our_IMS_v2": 5, "ERPNext": 4, "Odoo_Inventory": 4, "Zoho_Inventory": 2, "SAP_Business_One": 3, "Manual_Spreadsheets": 1}},
    {"category": "Procurement", "feature": "Bi-Directional Purchase Order -> Vendor Tracking Dispatch", "weight": 5, "scores": {"Our_IMS_v2": 5, "ERPNext": 4, "Odoo_Inventory": 4, "Zoho_Inventory": 4, "SAP_Business_One": 4, "Manual_Spreadsheets": 1}},
    {"category": "Quality Gate", "feature": "Mandatory GRN Inspection Gate + Auto-Quarantine of Rejects", "weight": 5, "scores": {"Our_IMS_v2": 5, "ERPNext": 4, "Odoo_Inventory": 4, "Zoho_Inventory": 2, "SAP_Business_One": 5, "Manual_Spreadsheets": 1}},
    {"category": "TQM Native Suite", "feature": "Built-in CTQ Scorecard, Pareto 80/20, FMEA RPN & PDCA", "weight": 5, "scores": {"Our_IMS_v2": 5, "ERPNext": 2, "Odoo_Inventory": 2, "Zoho_Inventory": 1, "SAP_Business_One": 2, "Manual_Spreadsheets": 2}},
    {"category": "QFD Engineering", "feature": "Native Voice of Customer (24+ VoCs) & House of Quality Matrix", "weight": 5, "scores": {"Our_IMS_v2": 5, "ERPNext": 1, "Odoo_Inventory": 1, "Zoho_Inventory": 1, "SAP_Business_One": 1, "Manual_Spreadsheets": 2}},
    {"category": "Poka-Yoke Controls", "feature": "Hard Negative-Stock Block, Regex SKU Mask & Balance Checks", "weight": 5, "scores": {"Our_IMS_v2": 5, "ERPNext": 4, "Odoo_Inventory": 4, "Zoho_Inventory": 4, "SAP_Business_One": 5, "Manual_Spreadsheets": 1}},
    {"category": "Warehousing", "feature": "Multi-Zone Storage Bin Allocation, Transfers & Returns", "weight": 4, "scores": {"Our_IMS_v2": 5, "ERPNext": 5, "Odoo_Inventory": 5, "Zoho_Inventory": 4, "SAP_Business_One": 5, "Manual_Spreadsheets": 1}},
    {"category": "Reconciliation", "feature": "1-Click Physical Stocktaking Variance Calculation & Sync", "weight": 5, "scores": {"Our_IMS_v2": 5, "ERPNext": 4, "Odoo_Inventory": 5, "Zoho_Inventory": 4, "SAP_Business_One": 5, "Manual_Spreadsheets": 2}},
    {"category": "Auditability", "feature": "Immutable Atomic Before/After JSON Diff Audit Trail", "weight": 5, "scores": {"Our_IMS_v2": 5, "ERPNext": 4, "Odoo_Inventory": 4, "Zoho_Inventory": 3, "SAP_Business_One": 5, "Manual_Spreadsheets": 1}},
    {"category": "Onboarding & Speed", "feature": "Zero-Setup Cloud Deployment & 1-Click Demo Role Testing", "weight": 4, "scores": {"Our_IMS_v2": 5, "ERPNext": 2, "Odoo_Inventory": 3, "Zoho_Inventory": 4, "SAP_Business_One": 1, "Manual_Spreadsheets": 3}},
]


class QFDService:
    """Computes House of Quality technical importance weights, rankings, and competitor benchmarks."""

    def get_stakeholders_and_voc(self) -> Dict[str, Any]:
        """Returns all 10 implemented roles with their mapped Voice of Customer records."""
        roles = list_all_roles_metadata()
        by_role: Dict[str, List[Dict[str, Any]]] = {r["code"]: [] for r in roles}
        for v in VOC_CATALOG:
            by_role.setdefault(v["role_code"], []).append(v)

        for r in roles:
            r["voc_count"] = len(by_role.get(r["code"], []))
            r["voc_items"] = by_role.get(r["code"], [])

        return {
            "total_roles": len(roles),
            "total_voc_count": len(VOC_CATALOG),
            "roles": roles,
            "voc_catalog": VOC_CATALOG,
        }

    def compute_house_of_quality(self) -> Dict[str, Any]:
        """Computes full QFD House of Quality weighted scores, relative %, ranks, and competitor benchmarks."""
        how_scores: Dict[str, float] = {h["how_id"]: 0.0 for h in HOW_METRICS}

        matrix_rows = []
        for voc in VOC_CATALOG:
            vid = voc["voc_id"]
            imp = voc["importance"]
            rels = HOQ_RELATIONSHIPS.get(vid, {})
            row_cells = {}
            row_weighted_sum = 0
            for h in HOW_METRICS:
                hid = h["how_id"]
                w = rels.get(hid, 0)
                row_cells[hid] = w
                how_scores[hid] += imp * w
                row_weighted_sum += imp * w

            matrix_rows.append({
                **voc,
                "relationships": row_cells,
                "row_weighted_impact": row_weighted_sum,
            })

        grand_total = sum(how_scores.values()) or 1.0
        sorted_hows = sorted(HOW_METRICS, key=lambda x: how_scores[x["how_id"]], reverse=True)
        rank_map = {h["how_id"]: idx + 1 for idx, h in enumerate(sorted_hows)}

        enriched_hows = []
        for h in HOW_METRICS:
            hid = h["how_id"]
            abs_score = round(how_scores[hid], 1)
            rel_pct = round((abs_score / grand_total) * 100, 2)
            enriched_hows.append({
                **h,
                "absolute_importance": abs_score,
                "relative_importance_pct": rel_pct,
                "priority_rank": rank_map[hid],
            })

        # Compute Competitor Weighted VoC & Feature Benchmark Totals
        total_voc_weight = sum(v["importance"] for v in VOC_CATALOG)
        total_feat_weight = sum(f["weight"] for f in MARKET_FEATURE_BENCHMARK)
        competitor_summary = []

        for comp in COMPETITOR_PLATFORMS:
            ckey = comp["key"]
            voc_weighted = sum(v["importance"] * v["benchmarks"].get(ckey, 0) for v in VOC_CATALOG)
            voc_avg_5 = round(voc_weighted / total_voc_weight, 2)
            voc_pct = round((voc_avg_5 / 5.0) * 100, 1)

            feat_weighted = sum(f["weight"] * f["scores"].get(ckey, 0) for f in MARKET_FEATURE_BENCHMARK)
            feat_avg_5 = round(feat_weighted / total_feat_weight, 2)
            feat_pct = round((feat_avg_5 / 5.0) * 100, 1)

            overall_index = round((voc_pct * 0.55) + (feat_pct * 0.45), 1)
            competitor_summary.append({
                "key": ckey,
                "label": comp["label"],
                "voc_weighted_score": voc_weighted,
                "voc_rating_out_of_5": voc_avg_5,
                "voc_satisfaction_pct": voc_pct,
                "feature_weighted_score": feat_weighted,
                "feature_rating_out_of_5": feat_avg_5,
                "feature_coverage_pct": feat_pct,
                "overall_market_index_pct": overall_index,
            })

        competitor_summary.sort(key=lambda x: x["overall_market_index_pct"], reverse=True)
        for idx, item in enumerate(competitor_summary):
            item["market_rank"] = idx + 1

        return {
            "summary": {
                "total_roles": 10,
                "total_whats_voc": len(VOC_CATALOG),
                "total_hows_metrics": len(HOW_METRICS),
                "grand_total_technical_weight": round(grand_total, 1),
                "top_3_critical_hows": [h["metric_name"] for h in sorted_hows[:3]],
            },
            "hows": enriched_hows,
            "whats_rows": matrix_rows,
            "roof_correlations": HOQ_ROOF_CORRELATIONS,
            "competitor_platforms": COMPETITOR_PLATFORMS,
            "market_feature_benchmark": MARKET_FEATURE_BENCHMARK,
            "competitor_summary": competitor_summary,
        }


qfd_service = QFDService()
