# Standard Operating Procedure: Outbound Sales Dispatch, Material Issue & Returns

1. **Outbound Sales Dispatch (`SALES_DISPATCH`)**: Deducts sold units atomically after verifying `dispatch_qty <= active_stock` (hard negative-stock Poka-Yoke block).
2. **Internal Departmental Issue (`DEPT_ISSUE`)**: Issues consumables/tools to internal production lines with requisition slip tracking.
3. **Customer Return Inward (`CUSTOMER_RETURN`)**: Restocks verified returned units with RMA/slip attribution and `IN` movement logging.
