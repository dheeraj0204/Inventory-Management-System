# Poka-Yoke Mistake-Proofing Controls Catalog (v2.0)

| Control ID | Process Stage | Failure Prevented | Mistake-Proofing Mechanism |
|---|---|---|---|
| `PY-01` | Item Master Registration | Duplicate or malformed SKUs | Uppercase regex validator + SQLite `UNIQUE` index + Auto-SKU generator |
| `PY-02` | Item Classification | Free-text category drift | Controlled 6-category dropdown & backend whitelist |
| `PY-03` | Warehouse Putaway | Invalid rack/bay codes | Controlled 8-zone `WAREHOUSE_BINS` taxonomy |
| `PY-04` | Outbound Sales Dispatch | Negative stock balances | Dual guard: `qty <= prod.quantity` check + SQLite `CHECK (quantity >= 0)` |
| `PY-05` | GRN Quality Gate | Uninspected or mismatched receipts | Mathematical invariant `Accepted + Rejected == Received` enforced atomically |
| `PY-06` | GRN Rejections | Defective items entering stock | Auto-diversion of `rejected_qty` to `damaged_stock_logs` + TQM `defects` |
| `PY-07` | PO Lifecycle | Tampering post-receipt | State-machine lock preventing edits once PO reaches `GRN Completed` |
| `PY-08` | Stock Adjustments | Unaccountable stock edits | Mandatory non-empty audit reason + append-only JSON before/after diff |
| `PY-09` | Cycle Stocktaking | Manual subtraction errors | Server-derived `variance = physical_qty - system_qty` |
| `PY-10` | Portal Security | Vendor/Staff over-privilege | 10-role RBAC permission mapping & isolated User vs Vendor portals |
