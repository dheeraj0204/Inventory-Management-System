# Standard Operating Procedure: Multi-Zone Storage Bins & Warehouse Transfers

## Standardized 8-Zone Warehouse Topology
1. `WH-A-01 (Main Electronics Bay)`
2. `WH-A-02 (Precision Instruments)`
3. `WH-B-01 (Heavy Furniture & Racks)`
4. `WH-B-02 (Stationery & Consumables)`
5. `WH-C-01 (Raw Materials Bulk Zone)`
6. `WH-C-02 (Accessories & Spare Parts)`
7. `QA-HOLD-01 (GRN Inspection Bay)`
8. `QUAR-Z-99 (Quarantine & Write-Off)`

## Internal Bin-to-Bin Transfer Rules
- Controlled dropdowns prevent typos or non-existent bin assignments.
- Transfer quantities cannot exceed active verified stock.
- Every transfer generates a unique `TRF-2026-XXX` code and JSON diff audit log.
