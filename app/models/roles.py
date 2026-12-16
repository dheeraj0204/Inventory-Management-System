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
}
