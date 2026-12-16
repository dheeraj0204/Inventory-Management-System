# Standard Operating Procedure: Procurement & Purchase Order Pipeline

1. **Trigger**: Low-stock alert on Executive Cockpit (`quantity <= reorder_level`) or scheduled replenishment by `Procurement_Officer` / `Manager`.
2. **Creation**: Select Item Master product in **Purchase & Suppliers**; system auto-links SKU, assigned supplier, and unit price to prevent transcription defects.
3. **Vendor Sync**: Status initializes as `Sent to Vendor` and immediately appears in the **Dedicated Vendor Partner Portal**.
4. **Vendor Fulfillment**: Vendor updates status to `Vendor Accepted` and `Vendor Dispatched` with a Tracking ID (`TRK-...`).
5. **Closure**: Upon Quality Inspector verification in **GRN & Quality Gate**, PO status locks permanently as `GRN Completed`.
