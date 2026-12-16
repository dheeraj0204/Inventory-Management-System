# Dedicated External Vendor Partner Portal Guide

## Architectural Separation & Live Data Sync
When a user signs in with the `Vendor` role (`vendor` / `vendor123`), the application routes exclusively to `#screen-vendor-portal` (**Vendor Partner Hub**), isolated from internal administrative mutations while sharing the live ACID SQLite database (`DATA_DIR/inventory_tqm.db`).

## Core Capabilities
1. **Live User Inventory Sync (`0ms SQL Lag`)**:
   - Automatically fetches all items registered or updated by internal Users.
   - Computes real-time replenishment urgency tiers: `CRITICAL` (0 stock), `HIGH` ($\le$ reorder level), `WATCH` ($\le 1.5\times$ reorder level), and `OPTIMAL`.
   - Calculates suggested restock quantities and estimated rupee supply opportunity.
2. **Incoming Purchase Order Fulfillment**:
   - Vendors view POs raised by Procurement Officers, click **Accept**, or **Dispatch** with shipment tracking codes and QC batch notes.
3. **Proactive Replenishment Dispatch**:
   - Vendors can proactively dispatch restock batches for low-stock User items, entering the User Operations GRN Quality Inspection queue automatically.
4. **Transparent Quality Scorecard**:
   - Live display of Vendor GRN Quality Acceptance Rate (%) derived from Quality Inspector GRN records.
