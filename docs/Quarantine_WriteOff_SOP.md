# Standard Operating Procedure: Damaged, Expired & Obsolete Stock Quarantine

1. **Classification**: Non-conforming floor stock is categorized under `Damaged`, `Expired`, `Obsolete`, or `GRN_Rejected`.
2. **Disposition Options**: `Quarantined`, `Return to Vendor`, or `Scrapped / Write-Off`.
3. **Financial Loss Valuation**: Automatically computes $\text{Loss (₹)} = \text{Quarantined Qty} \times \text{Item Master Unit Price}$ for `Finance_Analyst` reporting.
4. **Active Stock Protection**: Atomically deducts quarantined units from sellable/dispatchable inventory.
