# Standard Operating Procedure: Goods Receipt & Quality Inspection Gate (GRN)

1. **Inspection Mandate**: Vendor deliveries never increment usable stock directly; every shipment passes through `GRNService.record_grn_inspection`.
2. **Poka-Yoke Balance Law**: $\text{Accepted Qty} + \text{Rejected Qty} = \text{Received Qty}$ is enforced both in live UI feedback and backend transaction validation.
3. **Accepted Stock Putaway**: Only `accepted_qty` increments `products.quantity`, updates `storage_bin`, and logs an `IN` stock movement.
4. **Automatic Quarantine & Defect Checksheet**: Any `rejected_qty > 0` automatically creates a `GRN_Rejected` financial loss record in `damaged_stock_logs` and an open entry in the TQM `defects` checksheet.
