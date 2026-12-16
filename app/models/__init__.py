"""Models package initialization."""
from app.models.product import Product
from app.models.audit_log import AuditLog
from app.models.stock_movement import StockMovement
from app.models.tqm import Defect, FMEAItem, PDCARecord
from app.models.user import User
from app.models.roles import (
    ALLOWED_ROLES,
    ROLE_DEFINITIONS,
    RoleDefinition,
    get_portal_for_role,
    get_role_definition,
    has_permission,
    list_all_roles_metadata,
)
from app.models.erp_models import (
    DamagedStockLog,
    GRNInspection,
    PurchaseOrder,
    StocktakeAudit,
    WarehouseTransfer,
)

__all__ = [
    "Product",
    "AuditLog",
    "StockMovement",
    "Defect",
    "FMEAItem",
    "PDCARecord",
    "User",
    "ALLOWED_ROLES",
    "ROLE_DEFINITIONS",
    "RoleDefinition",
    "get_portal_for_role",
    "get_role_definition",
    "has_permission",
    "list_all_roles_metadata",
    "PurchaseOrder",
    "GRNInspection",
    "WarehouseTransfer",
    "StocktakeAudit",
    "DamagedStockLog",
]
