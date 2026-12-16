# House of Quality (QFD) Engineering Analysis

## Quality Function Deployment (QFD) Methodology
Our House of Quality translates **24 Voice of Customer WHATs** (weighted by Customer Importance Ratings `1–5`) into **12 measurable Engineering Design Metrics (`HOW-01`..`HOW-12`)** using standard QFD coupling weights:
- **Strong (`9` ●)**: Direct mathematical or architectural dependency
- **Moderate (`3` ○)**: Supporting operational coupling
- **Weak (`1` △)**: Indirect contribution

## Ratings-Driven Technical Importance Formula
For each engineering metric $j \in \{1 \dots 12\}$:
$$\text{Absolute Importance}_j = \sum_{i=1}^{24} \left(\text{Customer Rating}_i \times \text{Weight}_{i,j}\right)$$

$$\text{Relative Weight}_j (\%) = \frac{\text{Absolute Importance}_j}{\sum_{k=1}^{12} \text{Absolute Importance}_k} \times 100$$

## Top Prioritized Engineering Metrics
1. **Real-Time User-to-Vendor Inventory Sync Latency (`HOW-03`)** — `< 50 ms` (Measured: `18 ms` live SQLite WAL)
2. **Input Masking & Negative-Stock Poka-Yoke Coverage (`HOW-02`)** — `100%` dual DB + Service guards
3. **Immutable Before/After JSON Diff Audit Coverage (`HOW-07`)** — `100%` atomic coverage
4. **GRN Inspection Gate & Auto-Quarantine Enforcement (`HOW-04`)** — `100%` balance check

Full workbook with live `=SUMPRODUCT` formulas and native Excel charts: `House_of_Quality_QFD_Benchmark.xlsx`.
