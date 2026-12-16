"""Services package initialization."""
from app.services.product_service import ProductService
from app.services.inventory_service import InventoryService
from app.services.audit_service import AuditService
from app.services.tqm_service import TQMService
from app.services.auth_service import AuthService, auth_service
from app.services.procurement_service import ProcurementService, procurement_service
from app.services.grn_service import GRNService, grn_service
from app.services.warehouse_service import WarehouseService, warehouse_service
from app.services.vendor_portal_service import VendorPortalService, vendor_portal_service
from app.services.qfd_service import QFDService, qfd_service

product_service = ProductService()
inventory_service = InventoryService()
audit_service = AuditService()
tqm_service = TQMService()

__all__ = [
    "ProductService",
    "InventoryService",
    "AuditService",
    "TQMService",
    "AuthService",
    "ProcurementService",
    "GRNService",
    "WarehouseService",
    "VendorPortalService",
    "QFDService",
    "product_service",
    "inventory_service",
    "audit_service",
    "tqm_service",
    "auth_service",
    "procurement_service",
    "grn_service",
    "warehouse_service",
    "vendor_portal_service",
    "qfd_service",
]
