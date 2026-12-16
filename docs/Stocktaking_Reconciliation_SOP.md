# Standard Operating Procedure: Physical Stocktaking & Variance Reconciliation

1. **Cycle Count Input**: `Stock_Auditor` selects SKU and enters physically counted units (`physical_qty >= 0`).
2. **Automated Variance Formula**: $\text{Variance} = \text{Physical Qty} - \text{System Qty}$ computed server-side to prevent manual arithmetic defects.
3. **Atomic Reconciliation**: When `auto_reconcile=True`, updates `products.quantity`, logs `IN`/`OUT` movement delta, and records an immutable `STOCKTAKE` audit entry (`STK-2026-XXX`).
