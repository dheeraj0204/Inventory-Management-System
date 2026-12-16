"""Enterprise Role-Based Access Control (RBAC) definitions for 10 stakeholder roles."""

from dataclasses import dataclass, field
from typing import Dict, List


@dataclass(frozen=True)
class RoleDefinition:
    """Metadata, portal routing, and granular permissions for an IMS role."""
    code: str
    display_name: str
    portal_type: str  # 'user' or 'vendor'
    department: str
    badge_color: str
    default_section: str
    description: str
    permissions: List[str] = field(default_factory=list)
    demo_username: str = ""
    demo_password: str = ""
    demo_full_name: str = ""
    demo_email: str = ""


ROLE_DEFINITIONS: Dict[str, RoleDefinition] = {
    "Admin": RoleDefinition(
        code="Admin",
        display_name="System Administrator",
        portal_type="user",
        department="IT & Enterprise Governance",
        badge_color="#6366F1",
        default_section="cockpit",
        description="Full master control across catalog, ERP workflows, TQM analytics, RBAC, and vendor sync.",
        permissions=[
            "catalog_read", "catalog_write", "catalog_delete",
            "stock_adjust", "po_manage", "grn_inspect",
            "warehouse_transfer", "dispatch_issue", "stocktake_reconcile",
            "quarantine_writeoff", "tqm_manage", "finance_valuation",
            "audit_read", "vendor_portal_preview", "user_admin",
        ],
        demo_username="admin",
        demo_password="admin123",
        demo_full_name="Aarav Mehta (System Admin)",
        demo_email="admin@inventory.local",
    ),
    "Manager": RoleDefinition(
        code="Manager",
        display_name="Inventory Operations Manager",
        portal_type="user",
        department="Operations & Supply Chain",
        badge_color="#06B6D4",
        default_section="cockpit",
        description="Oversees stock policies, reorder levels, procurement approvals, and operational KPIs.",
        permissions=[
            "catalog_read", "catalog_write", "stock_adjust",
            "po_manage", "grn_inspect", "warehouse_transfer",
            "dispatch_issue", "stocktake_reconcile", "quarantine_writeoff",
            "tqm_manage", "finance_valuation", "audit_read",
        ],
        demo_username="manager",
        demo_password="manager123",
        demo_full_name="Priya Nair (Operations Manager)",
        demo_email="manager@inventory.local",
    ),
    "Procurement_Officer": RoleDefinition(
        code="Procurement_Officer",
        display_name="Procurement & Purchase Officer",
        portal_type="user",
        department="Purchasing & Supplier Relations",
        badge_color="#3B82F6",
        default_section="procurement",
        description="Raises Purchase Orders for low-stock items, coordinates vendor replenishment & lead times.",
        permissions=[
            "catalog_read", "catalog_write", "po_manage",
            "finance_valuation", "audit_read",
        ],
        demo_username="procurement",
        demo_password="procure123",
        demo_full_name="Rohan Deshmukh (Procurement Officer)",
        demo_email="procurement@inventory.local",
    ),
    "Quality_Inspector": RoleDefinition(
        code="Quality_Inspector",
        display_name="GRN & TQM Quality Inspector",
        portal_type="user",
        department="Total Quality Assurance",
        badge_color="#10B981",
        default_section="grn",
        description="Executes Goods Receipt Note (GRN) quality inspections, logs defects, and monitors CTQ/FMEA.",
        permissions=[
            "catalog_read", "grn_inspect", "quarantine_writeoff",
            "tqm_manage", "audit_read",
        ],
        demo_username="quality",
        demo_password="quality123",
        demo_full_name="Dr. Neha Kulkarni (Quality Lead)",
        demo_email="quality@inventory.local",
    ),
    "Warehouse_Supervisor": RoleDefinition(
        code="Warehouse_Supervisor",
        display_name="Warehouse & Storage Supervisor",
        portal_type="user",
        department="Warehousing & Bin Logistics",
        badge_color="#8B5CF6",
        default_section="warehouse",
        description="Manages multi-warehouse zones, storage bins, internal stock transfers, and putaway.",
        permissions=[
            "catalog_read", "stock_adjust", "warehouse_transfer",
            "grn_inspect", "quarantine_writeoff", "audit_read",
        ],
        demo_username="supervisor",
        demo_password="super123",
        demo_full_name="Vikram Singh (Warehouse Supervisor)",
        demo_email="supervisor@inventory.local",
    ),
    "Dispatch_Coordinator": RoleDefinition(
        code="Dispatch_Coordinator",
        display_name="Dispatch & Material Issue Lead",
        portal_type="user",
        department="Outbound Sales & Dispatch",
        badge_color="#F59E0B",
        default_section="dispatch",
        description="Coordinates outbound sales dispatch, departmental material issues, and customer returns.",
        permissions=[
            "catalog_read", "stock_adjust", "dispatch_issue",
            "warehouse_transfer", "audit_read",
        ],
        demo_username="dispatch",
        demo_password="dispatch123",
        demo_full_name="Karan Malhotra (Dispatch Lead)",
        demo_email="dispatch@inventory.local",
    ),
    "Stock_Auditor": RoleDefinition(
        code="Stock_Auditor",
        display_name="Physical Stocktaking Auditor",
        portal_type="user",
        department="Internal Audit & Reconciliation",
        badge_color="#EC4899",
        default_section="reconciliation",
        description="Performs cycle counts, physical vs system variance reconciliation, and JSON audit reviews.",
        permissions=[
            "catalog_read", "stocktake_reconcile", "quarantine_writeoff",
            "tqm_manage", "audit_read",
        ],
        demo_username="auditor",
        demo_password="audit123",
        demo_full_name="Ananya Iyer (Senior Stock Auditor)",
        demo_email="auditor@inventory.local",
    ),
    "Finance_Analyst": RoleDefinition(
        code="Finance_Analyst",
        display_name="Inventory Finance & Cost Analyst",
        portal_type="user",
        department="Finance & Asset Valuation",
        badge_color="#14B8A6",
        default_section="cockpit",
        description="Tracks inventory capital valuation, category cost breakdown, PO spend, and write-off losses.",
        permissions=[
            "catalog_read", "finance_valuation", "audit_read",
        ],
        demo_username="finance",
        demo_password="finance123",
        demo_full_name="Siddharth Rao (Finance Analyst)",
        demo_email="finance@inventory.local",
    ),
    "Staff": RoleDefinition(
        code="Staff",
        display_name="Warehouse Store Operator",
        portal_type="user",
        department="Store Floor Operations",
        badge_color="#64748B",
        default_section="catalog",
        description="Executes daily SKU lookups, bin checks, stock verification, and floor movement viewing.",
        permissions=[
            "catalog_read", "audit_read",
        ],
        demo_username="staff",
        demo_password="staff123",
        demo_full_name="Rahul Verma (Store Operator)",
        demo_email="staff@inventory.local",
    ),
    "Vendor": RoleDefinition(
        code="Vendor",
        display_name="External Vendor & Supplier Partner",
        portal_type="vendor",
        department="External Supply Partner Portal",
        badge_color="#F43F5E",
        default_section="vendor_inventory",
        description="Dedicated Vendor Portal: live access to user inventory stock levels, low-stock alerts, PO fulfillment, and restock dispatches.",
        permissions=[
            "vendor_portal", "vendor_inventory_sync", "vendor_po_fulfill", "vendor_supply_propose",
        ],
        demo_username="vendor",
        demo_password="vendor123",
        demo_full_name="Apex & VisionTech Supply Partner",
        demo_email="vendor@partner.local",
    ),
}

ALLOWED_ROLES: tuple = tuple(ROLE_DEFINITIONS.keys())


def get_role_definition(role_code: str) -> RoleDefinition:
    """Returns RoleDefinition for role_code, falling back safely to Staff."""
    return ROLE_DEFINITIONS.get(role_code, ROLE_DEFINITIONS["Staff"])


def has_permission(role_code: str, permission: str) -> bool:
    """Checks whether a given role grants a specific capability."""
    role_def = get_role_definition(role_code)
    return permission in role_def.permissions or role_code == "Admin"


def get_portal_for_role(role_code: str) -> str:
    """Determines whether role routes to 'user' operations portal or 'vendor' partner portal."""
    return get_role_definition(role_code).portal_type


def list_all_roles_metadata() -> List[dict]:
    """Serializes all 10 role definitions for UI rendering and RBAC matrices."""
    return [
        {
            "code": r.code,
            "display_name": r.display_name,
            "portal_type": r.portal_type,
            "department": r.department,
            "badge_color": r.badge_color,
            "default_section": r.default_section,
            "description": r.description,
            "permissions": list(r.permissions),
            "demo_username": r.demo_username,
            "demo_password": r.demo_password,
            "demo_full_name": r.demo_full_name,
            "demo_email": r.demo_email,
        }
        for r in ROLE_DEFINITIONS.values()
    ]

