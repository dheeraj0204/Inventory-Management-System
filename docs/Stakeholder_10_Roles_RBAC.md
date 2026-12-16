# 10 Implemented Stakeholder Roles & RBAC Matrix (v2.0)

The Inventory Management System v2.0 implements **10 distinct operational, governance, financial, quality, and external vendor roles** routed across two isolated portals:

## 1. User Operations Workspace (9 Internal Roles)
| Role Code | Display Title | Department | Default Module | Demo Login |
|---|---|---|---|---|
| `Admin` | System Administrator | IT & Enterprise Governance | Executive Cockpit | `admin` / `admin123` |
| `Manager` | Inventory Operations Manager | Operations & Supply Chain | Executive Cockpit | `manager` / `manager123` |
| `Procurement_Officer` | Procurement & Purchase Officer | Purchasing & Supplier Relations | Purchase & Suppliers | `procurement` / `procure123` |
| `Quality_Inspector` | GRN & TQM Quality Inspector | Total Quality Assurance | GRN & Quality Gate | `quality` / `quality123` |
| `Warehouse_Supervisor` | Warehouse & Storage Supervisor | Warehousing & Bin Logistics | Storage Bins & Transfers | `supervisor` / `super123` |
| `Dispatch_Coordinator` | Dispatch & Material Issue Lead | Outbound Sales & Dispatch | Dispatch & Returns | `dispatch` / `dispatch123` |
| `Stock_Auditor` | Physical Stocktaking Auditor | Internal Audit & Reconciliation | Stocktaking & Quarantine | `auditor` / `audit123` |
| `Finance_Analyst` | Inventory Finance & Cost Analyst | Finance & Asset Valuation | Executive Cockpit | `finance` / `finance123` |
| `Staff` | Warehouse Store Operator | Store Floor Operations | Item Master & Catalog | `staff` / `staff123` |

## 2. Dedicated External Vendor Partner Portal (1 External Role)
| Role Code | Display Title | Department | Default Module | Demo Login |
|---|---|---|---|---|
| `Vendor` | External Vendor & Supplier Partner | External Supply Partner Portal | Live User Inventory Feed | `vendor` / `vendor123` |
