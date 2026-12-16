# REST API Reference — Inventory Management System v2.0

## Authentication & 10-Role RBAC (`auth_bp`)
- `GET /api/auth/me` — Active session state & role capabilities
- `GET /api/auth/roles` — Full metadata for all 10 stakeholder roles
- `GET /api/auth/demo-users` — 1-click demo credentials across User & Vendor portals
- `POST /api/auth/login` | `POST /api/auth/register` | `POST /api/auth/logout`

## Item Master, Stock Valuation & Audit (`catalog_bp`)
- `GET/POST /api/products` | `GET/PUT/DELETE /api/products/<product_id>`
- `POST /api/inventory/adjust` | `GET /api/inventory/summary` | `GET /api/inventory/movements`
- `GET /api/audit/logs` | `GET /api/exports/csv/inventory`

## ERP Supply Chain Workflows (`erp_bp`)
- `GET/POST /api/erp/purchase-orders` | `POST /api/erp/purchase-orders/<po_number>/status`
- `GET/POST /api/erp/grn` | `GET/POST /api/erp/transfers`
- `GET/POST /api/erp/stocktakes` | `GET/POST /api/erp/quarantine`

## Dedicated Vendor Partner Sync (`vendor_bp`)
- `GET /api/vendor/feed` — Real-time User inventory catalog, urgency tiers, POs & GRN pass rate
- `POST /api/vendor/po/<po_number>/respond` | `POST /api/vendor/proactive-shipment`

## TQM, QFD House of Quality & Excel Exports (`tqm_qfd_bp`)
- `GET /api/tqm/summary` | `GET/POST /api/tqm/defects` | `POST /api/tqm/defects/<code>/resolve`
- `GET /api/tqm/fmea` | `GET /api/tqm/pdca`
- `GET /api/qfd/stakeholders-voc` | `GET /api/qfd/house-of-quality`
- `GET /api/exports/excel/stakeholders-voc` | `GET /api/exports/excel/house-of-quality`
