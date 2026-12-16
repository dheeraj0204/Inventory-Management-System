"""Generates comprehensive Hinglish Project Summary, Process Flow, TQM/FMEA/HoQ Viva Q&A & Real Hosting PDF."""

from pathlib import Path
import textwrap
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.backends.backend_pdf import PdfPages

PROJECT_ROOT = Path(__file__).resolve().parent.parent


class HinglishPDFBuilder:
    def __init__(self, out_path: Path):
        self.out_path = out_path
        self.pdf = PdfPages(str(out_path))
        self.fig = None
        self.ax = None
        self.y = 10.2
        self.page_num = 0

    def new_page(self, subtitle="PROJECT SUMMARY • PROCESS FLOW • TQM VIVA • HOSTING"):
        if self.fig is not None:
            self.pdf.savefig(self.fig, dpi=150)
            plt.close(self.fig)

        self.page_num += 1
        self.fig = plt.figure(figsize=(8.27, 11.69))  # A4
        self.ax = self.fig.add_axes([0, 0, 1, 1])
        self.ax.set_xlim(0, 8.27)
        self.ax.set_ylim(0, 11.69)
        self.ax.axis("off")

        # Clean Violet/Navy SaaS Header
        self.ax.add_patch(patches.Rectangle((0, 10.74), 8.27, 0.95, facecolor="#0F172A", edgecolor="none"))
        self.ax.add_patch(patches.Rectangle((0, 10.70), 8.27, 0.04, facecolor="#7C3AED", edgecolor="none"))

        self.ax.text(0.55, 11.36, "INVENTORY MANAGEMENT SYSTEM (InventoryPro v2.0)", fontsize=12.5, fontweight="bold", color="#FFFFFF")
        self.ax.text(0.55, 11.06, "Complete Hinglish Guide: Process Flow, Stakeholders, FMEA, House of Quality & Real Hosting", fontsize=8.8, color="#C4B5FD")
        self.ax.text(0.55, 10.82, subtitle, fontsize=7.8, color="#94A3B8")

        # Footer
        self.ax.add_patch(patches.Rectangle((0.55, 0.52), 7.17, 0.012, facecolor="#CBD5E1", edgecolor="none"))
        self.ax.text(0.55, 0.34, "Inventory Management System • TQM & QFD Viva Defense + Production Hosting Guide (Hinglish)", fontsize=7.8, color="#64748B")
        self.ax.text(7.72, 0.34, f"Page {self.page_num}", fontsize=8, fontweight="bold", color="#0F172A", ha="right")

        self.y = 10.38

    def ensure_space(self, needed, subtitle="PROJECT SUMMARY • PROCESS FLOW • TQM VIVA • HOSTING"):
        if self.y - needed < 0.72:
            self.new_page(subtitle)

    def section_banner(self, title, desc=""):
        self.ensure_space(0.85)
        self.ax.add_patch(
            patches.FancyBboxPatch(
                (0.55, self.y - 0.34), 7.17, 0.34,
                boxstyle="round,pad=0.02,rounding_size=0.05",
                facecolor="#7C3AED", edgecolor="none",
            )
        )
        self.ax.text(0.70, self.y - 0.21, title, fontsize=10, fontweight="bold", color="#FFFFFF")
        self.y -= 0.46
        if desc:
            self.ax.text(0.58, self.y, desc, fontsize=8.3, color="#475569", fontstyle="italic")
            self.y -= 0.22

    def card(self, title, lines, accent="#7C3AED", bg="#F8FAFC", tag=None):
        wrapped_blocks = []
        total_lines = 0
        for line in lines:
            w = textwrap.wrap(line, width=92) or [""]
            wrapped_blocks.append(w)
            total_lines += len(w)

        box_h = 0.36 + (total_lines * 0.168) + 0.08
        self.ensure_space(box_h + 0.12)

        y_bottom = self.y - box_h
        self.ax.add_patch(
            patches.FancyBboxPatch(
                (0.55, y_bottom), 7.17, box_h,
                boxstyle="round,pad=0.02,rounding_size=0.06",
                facecolor=bg, edgecolor="#CBD5E1", linewidth=0.8,
            )
        )
        # Left accent strip
        self.ax.add_patch(patches.Rectangle((0.55, y_bottom + 0.04), 0.06, box_h - 0.08, facecolor=accent, edgecolor="none"))

        self.ax.text(0.72, self.y - 0.22, title, fontsize=9.2, fontweight="bold", color="#0F172A")
        if tag:
            self.ax.text(7.58, self.y - 0.22, tag, fontsize=7.6, fontweight="bold", color=accent, ha="right")

        cur_y = self.y - 0.42
        for block in wrapped_blocks:
            for sub in block:
                self.ax.text(0.72, cur_y, sub, fontsize=8.2, color="#334155")
                cur_y -= 0.168
        self.y = y_bottom - 0.14

    def close(self):
        if self.fig is not None:
            self.pdf.savefig(self.fig, dpi=150)
            plt.close(self.fig)
        self.pdf.close()


def build_hinglish_viva_pdf(output_path: Path) -> Path:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    b = HinglishPDFBuilder(output_path)

    # =========================================================================
    # PAGE 1: PROJECT OVERVIEW + ARCHITECTURE + 10-MODULE PROCESS FLOW
    # =========================================================================
    b.new_page("SECTION 1: PROJECT OVERVIEW & END-TO-END PROCESS FLOW")

    b.section_banner(
        "1. PROJECT OVERVIEW — INVENTORY MANAGEMENT SYSTEM (InventoryPro v2.0)",
        "Simple Hinglish summary jo aap presentation / viva me 1 minute me explain kar sakte ho:",
    )

    b.card(
        "Project Kya Hai aur Kyu Banaya?",
        [
            "• Yeh ek Enterprise-grade Inventory Management System + TQM (Total Quality Management) Web & Desktop Application hai.",
            "• Problem Statement: Normal manual Excel ya basic inventory apps me wrong SKU, negative stock dispatch, duplicate entries, bina inspection ke defective maal store hona, aur zero audit trail jaise major defects aate hain.",
            "• Solution: Humne Python (Flask + SQLite WAL ACID database) par ek clean SaaS web app banaya jisme 10 Stakeholder Roles, separate User Operations Portal + Dedicated Vendor Partner Portal, Poka-Yoke mistake-proofing gates, aur built-in QFD House of Quality + FMEA analytics hai.",
            "• Tech Stack: Python 3.13, Flask REST Blueprints, SQLite with Foreign Keys + CHECK constraints, PBKDF2 SHA-256 auth, XlsxWriter Excel engine, Tailwind SaaS Light/Dark UI, aur 96 automated Pytest test cases.",
        ],
        accent="#7C3AED",
        tag="CORE SUMMARY",
    )

    b.section_banner(
        "2. COMPLETE END-TO-END PROCESS FLOW (10 CONNECTED MODULES)",
        "User jab koi item add karta hai se lekar Vendor sync, GRN inspection, dispatch aur audit tak:",
    )

    steps = [
        ("Step 1: Auth & 10-Role RBAC Gate", [
            "User/Vendor Sign In karta hai. System role check karke usko automatically User Operations Workspace (9 internal roles) ya Dedicated Vendor Partner Portal (Vendor role) me route karta hai. Passwords PBKDF2-HMAC-SHA256 (100k iterations) se hashed rehte hain."
        ], "#7C3AED"),
        ("Step 2: Item Master & Classification (Poka-Yoke Entry)", [
            "Admin/Manager '+ Add Product' se SKU register karta hai. Regex SKU validation, duplicate SKU UNIQUE lock, positive price (>0), controlled 6-category dropdown, aur 8 standardized warehouse storage bins enforce hote hain."
        ], "#2563EB"),
        ("Step 3: Real-Time User -> Vendor Portal Sync (0ms SQL Sync)", [
            "Jaise hi User koi product create ya stock update karta hai, Vendor Portal par 'Live User Inventory Sync' me wo item turant fetch ho jata hai with Urgency Tier (CRITICAL / HIGH / WATCH / OPTIMAL) aur Suggested Restock Qty."
        ], "#0F766E"),
        ("Step 4: Purchase Order (PO) & Vendor Fulfillment", [
            "Low stock dekh kar Procurement Officer 1-click PO raise karta hai ('Sent to Vendor'). Vendor apne portal me PO ko 'Accept' aur Tracking ID ke sath 'Dispatch' karta hai ('Vendor Dispatched')."
        ], "#0284C7"),
        ("Step 5: GRN Quality Inspection Gate (Zero-Defect Barrier)", [
            "Vendor ka maal seedha active stock me nahi jata! Quality Inspector GRN Gate par check karta hai. Poka-Yoke rule: Accepted + Rejected == Received. Sirf Accepted qty active stock me add hoti hai; Rejected qty auto-Quarantine aur TQM Defect Checksheet me chali jati hai."
        ], "#059669"),
        ("Step 6: Storage Bins, Outbound Dispatch, Returns, Stocktake & Quarantine", [
            "Warehouse Supervisor bin transfers karta hai; Dispatch Coordinator outbound sales dispatch karta hai (Negative-Stock Poka-Yoke block ke sath); Stock Auditor cycle-count physical vs system variance reconcile karta hai; Damaged/Expired maal write-off with Rupee loss tracking."
        ], "#D97706"),
        ("Step 7: Immutable Audit Trail & Live TQM/QFD Analytics", [
            "Har CREATE, UPDATE, STOCK_ADJUSTMENT, DELETE par before-and-after JSON diff immutable audit_logs table me save hota hai. CTQ scorecard, Pareto 80/20, FMEA RPN, PDCA aur House of Quality live metrics update hote rehte hain."
        ], "#DC2626"),
    ]
    for st_title, st_lines, col in steps:
        b.card(st_title, st_lines, accent=col, bg="#FFFFFF")

    # =========================================================================
    # PAGE 2: 10 STAKEHOLDER ROLES + 24 VOICE OF CUSTOMER (VoC)
    # =========================================================================
    b.new_page("SECTION 2: 10 STAKEHOLDER ROLES & VOICE OF CUSTOMER (24 VoCs)")

    b.section_banner(
        "3. STAKEHOLDER ROLES & VOICE OF CUSTOMER (10 ROLES, 24+ VoCs)",
        "Sir agar puche 'Kaun-kaun se stakeholders hain aur unke Voice of Customer kya hain?' toh yeh answer dena:",
    )

    roles_summary = [
        ("1. Admin (admin / admin123) -> User Portal", [
            "• Role: Full system master control, user/RBAC governance, audit trail oversight & vendor preview.",
            "• VoC-01/02/03: Strict 10-role isolation, 100% immutable JSON diff audit trail, zero-install fast web onboarding."
        ]),
        ("2. Inventory Operations Manager (manager / manager123) -> User Portal", [
            "• Role: Executive KPI cockpit, reorder level policy, category taxonomy & PO oversight.",
            "• VoC-04/05/06: Real-time low-stock alerts, live ₹ valuation scorecard, forced standardized SKU/categories."
        ]),
        ("3. Procurement Officer (procurement / procure123) -> User Portal", [
            "• Role: Raises POs linked to Item Master & tracks vendor dispatch status.",
            "• VoC-07/08: 1-click PO generation pre-filled from Item Master; live PO tracking without WhatsApp follow-ups."
        ]),
        ("4. GRN & TQM Quality Inspector (quality / quality123) -> User Portal", [
            "• Role: Incoming GRN inspection gate, Pareto/FMEA quality control & vendor pass-rate scoring.",
            "• VoC-09/10/11: Defective vendor batches kabhi active stock me na ghusein; built-in Pareto/FMEA/HoQ; auto vendor rejection tracking."
        ]),
        ("5. Warehouse & Storage Supervisor (supervisor / super123) -> User Portal", [
            "• Role: Manages 8 storage bins (WH-A, WH-B, WH-C, QA-HOLD, QUAR) & zone transfers.",
            "• VoC-12/13: Exact rack/bin visibility per SKU; 1-click damaged/expired stock quarantine."
        ]),
        ("6. Dispatch & Material Issue Lead (dispatch / dispatch123) -> User Portal", [
            "• Role: Outbound sales dispatch, department material issues & customer RMA returns.",
            "• VoC-14/15: Hard block on negative stock dispatch; traceable customer returns with slip references."
        ]),
        ("7. Physical Stocktaking Auditor (auditor / audit123) -> User Portal", [
            "• Role: Cycle counts, physical vs system variance reconciliation & audit log investigation.",
            "• VoC-16/17: Auto variance formula (Physical - System) + 1-click atomic reconciliation; fast audit search."
        ]),
        ("8. Inventory Finance Analyst (finance / finance123) -> User Portal", [
            "• Role: Capital valuation tracking, PO spend monitoring & quarantine write-off loss.",
            "• VoC-18/19: Category-wise ₹ valuation precision; automatic ₹ financial loss calculation on scrap/rejects."
        ]),
        ("9. Warehouse Store Operator (staff / staff123) -> User Portal", [
            "• Role: Floor SKU lookup, bin verification & product deep-link details.",
            "• VoC-20/21: Sub-second partial SKU search + clean clutter-free UI showing only relevant actions."
        ]),
        ("10. External Vendor & Supplier Partner (vendor / vendor123) -> SEPARATE VENDOR PORTAL", [
            "• Role: Dedicated Partner Portal fetching all User-created items live with urgency tiers & PO dispatch.",
            "• VoC-22/23/24: Separate portal with real-time User inventory feed, self-service PO dispatch & transparent GRN quality %."
        ]),
    ]
    for r_t, r_l in roles_summary:
        b.card(r_t, r_l, accent="#0F766E" if "VENDOR" in r_t else "#4F46E5", bg="#FFFFFF")

    # =========================================================================
    # PAGE 3: TQM VIVA COUNTER QUESTIONS — FMEA, POKA-YOKE, PARETO, CTQ
    # =========================================================================
    b.new_page("SECTION 3: TQM VIVA QUESTIONS — CTQ, PARETO, FMEA & POKA-YOKE")

    b.section_banner(
        "4. TQM VIVA COUNTER QUESTIONS & SMART HINGLISH ANSWERS",
        "External/Professor viva me kaunse tough sawaal puch sakte hain aur unka crisp technical answer:",
    )

    qas_tqm = [
        ("Q1: Aapke project me TQM kaise implement hua hai? Sirf naam hai ya actual statistical tools hain?", [
            "Ans: Sirf theory nahi, humne 6 live data-driven TQM tools code kiye hain directly SQLite database par: (1) CTQ Scorecard (5 metrics: Qty Integrity, SKU Uniqueness, Data Completeness, Category Compliance, Audit Traceability), (2) Pareto 80/20 Chart jo SQL defect counts se automatically 'Vital Few' nikalta hai, (3) Ishikawa Fishbone root causes, (4) FMEA RPN Table, (5) Deming PDCA tracker, aur (6) QFD House of Quality."
        ], "TQM OVERVIEW"),
        ("Q2: FMEA kya hota hai aur RPN kaise calculate hota hai? Aapke system ka highest RPN risk kya hai?", [
            "Ans: FMEA matlab Failure Mode and Effects Analysis — yeh proactive risk assessment tool hai jo system fail hone se pehle high-risk bottlenecks pakadta hai. Formula hai: RPN (Risk Priority Number) = Severity (1-10) × Occurrence (1-10) × Detection (1-10).",
            "Example: Agar 'Negative Stock Dispatch' ya 'Unvalidated Manual Entry' ka Severity=9, Occurrence=6, Detection=5 hai toh RPN = 270. Humne usse mitigate karne ke liye Poka-Yoke controls lagaye (CHECK quantity >= 0 + regex validator), jisse Occurrence aur Detection score drop hoke post-control RPN minimum ho jata hai."
        ], "FMEA & RPN"),
        ("Q3: Poka-Yoke kya hai aur aapne app me kahan-kahan lagaya hai? (Mistake-Proofing)", [
            "Ans: Poka-Yoke Japanese TQM concept hai jiska matlab hai 'Mistake-Proofing' — system ko aise design karna ki user galti kar hi na sake. Humare system me 10 Poka-Yoke gates hain:",
            "1) Negative Stock Block: Sales dispatch me qty > available stock daalne par backend + SQLite CHECK(quantity>=0) block kar deta hai.  2) GRN Balance Gate: Accepted + Rejected == Received na ho toh GRN submit nahi hota.  3) Duplicate SKU Block: SQLite UNIQUE index + case-insensitive check.  4) Controlled Categories & Bins dropdowns (free-text typos impossible).  5) Mandatory Audit Reason: Bina reason likhe stock adjustment blocked hai."
        ], "POKA-YOKE"),
        ("Q4: Pareto 80/20 rule aapke defect checksheet me kaise kaam karta hai?", [
            "Ans: Pareto principle kehta hai ~80% problems ~20% 'Vital Few' root causes se aati hain. Humara TQMService SQLite defects table ko category-wise SUM(occurrence_count) DESC sort karta hai aur cumulative percentage calculate karta hai. Isse pata chalta hai ki 'Invalid Input', 'Stock Mismatch' aur 'Duplicate Identifier' top vital-few causes hain, isliye humne sabse pehle input masking aur GRN gates banaye."
        ], "PARETO 80/20"),
    ]
    for qt, ql, tag in qas_tqm:
        b.card(qt, ql, accent="#7C3AED", bg="#F8FAFC", tag=tag)

    # =========================================================================
    # PAGE 4: HOUSE OF QUALITY (QFD) + BENCHMARKING + REAL-WORLD HOSTING
    # =========================================================================
    b.new_page("SECTION 4: HOUSE OF QUALITY, COMPETITOR BENCHMARK & REAL HOSTING")

    b.section_banner(
        "5. HOUSE OF QUALITY (QFD) & COMPETITOR BENCHMARK VIVA QUESTIONS",
        "Professor agar House of Quality Excel aur Competitor Comparison par cross-question karein:",
    )

    qas_qfd = [
        ("Q5: House of Quality (QFD) kya hota hai aur ratings se priority kaise nikal ke aayi?", [
            "Ans: House of Quality (Quality Function Deployment - QFD) Customer ki zarooraton ('WHATs' — humare 24 Voice of Customer items) ko Engineering Design Metrics ('HOWs' — humare 12 measurable technical specs) se mathematically map karta hai.",
            "Calculation: Har VoC ka Customer Rating (1 to 5) hai aur relationship matrix me weights hain: Strong=9 (●), Moderate=3 (○), Weak=1 (△). Excel sheet me formula =SUMPRODUCT(Customer_Ratings, Weight_Column) use hua hai. Isse jo metric sabse zyada customer-rated pain points solve karta hai (jaise Real-Time Vendor Sync HOW-03, Poka-Yoke Rules HOW-02, JSON Audit Trail HOW-07), uska Absolute Score & Rank #1/#2/#3 apne aap nikal kar aata hai!"
        ], "QFD / HoQ"),
        ("Q6: House of Quality ke 'Roof' (Technical Correlation Matrix) ka kya role hai?", [
            "Ans: HoQ ka Roof dikhata hai ki engineering metrics aapas me support karti hain ('++' Strong Positive, '+' Positive) ya trade-off karti hain ('-' Negative). Jaise: (HOW-01 10-Role RBAC) aur (HOW-03 Live Vendor Sync) ka '++' relation hai kyunki role isolation ki wajah se vendor bina security risk live stock dekh sakta hai. Lekin (HOW-07 Full JSON Audit Diff) aur (HOW-12 Ultra-Low Latency) ke beech '-' minor trade-off (~3ms write overhead) hai, jise humne SQLite WAL mode se optimize kiya."
        ], "QFD ROOF"),
        ("Q7: Aapne Market & Feature Benchmarking kin platforms se ki aur aapka system unse better kyu hai?", [
            "Ans: Humne 6 platforms compare kiye: Our IMS v2.0 vs ERPNext, Odoo Inventory, Zoho Inventory, SAP Business One, aur Manual Excel — across 24 VoC Ratings + 12 Market Feature Dimensions.",
            "Result: Odoo aur ERPNext general ERP me strong hain (80.8% & 76.5% market index), SAP finance/audit me strong hai (78.9%), aur Zoho SMB UI me easy hai (64.6%) — lekin kisi me bhi native TQM suite (CTQ + Pareto + FMEA RPN + House of Quality Excel) aur 0ms separate Vendor Sync ek clean lightweight SaaS UI me built-in nahi hai. Humara system 100% VoC & Feature coverage deta hai."
        ], "BENCHMARKING"),
    ]
    for qt, ql, tag in qas_qfd:
        b.card(qt, ql, accent="#059669", bg="#FFFFFF", tag=tag)

    b.section_banner(
        "6. ASLIYAT MEI KISPE HOST KROGE? (REAL-WORLD PRODUCTION HOSTING ANSWER)",
        "Bahut important Viva Question: 'Demo ke liye toh theek hai, par agar company me 10,000 users ke liye deploy karna ho toh asliyat me kispe host kroge?'",
    )

    b.card(
        "Q8: Prototype vs Real-World Production Hosting Architecture (Honest Engineering Answer)",
        [
            "• Current Live Demo Hosting (Embarko Cloud): Abhi live demonstration aur viva testing ke liye humne app ko Embarko Cloud (`https://ims-tqm-3d-enterprise.embarko.app`) par host kiya hai kyunki Embarko bina Dockerfile overhead ke Python Flask + persistent `DATA_DIR` SQLite (Litestream replication) instant cloud URL deta hai.",
            "• Asliyat me Enterprise Production Hosting Stack (When Scaling to Multi-Branch Factories / 10,000+ Concurrent Users):",
            "  1. Compute & App Hosting: AWS ECS (Fargate) / Railway / Render / DigitalOcean App Platform par Dockerized Python app run karenge behind **Gunicorn (4-8 WSGI workers)** + **Nginx Reverse Proxy** (SSL/TLS HTTPS termination, gzip compression, rate limiting) — kyunki Flask dev server sirf single-process testing ke liye hota hai.",
            "  2. Database Upgrade (SQLite -> Managed PostgreSQL): Real multi-warehouse concurrency ke liye local SQLite ki jagah **AWS RDS PostgreSQL** (ya Supabase / Neon Postgres) use karenge with connection pooling (`pgbouncer`), Multi-AZ failover, aur daily automated point-in-time backups (PITR).",
            "  3. Caching, Sessions & Async Alerts: **Redis** use karenge session storage, rate-limiting aur low-stock email/WhatsApp/Slack alert queues (Celery / background workers) ke liye.",
            "  4. File & Excel Report Storage: **AWS S3** / Cloudflare R2 buckets par generated PDFs, Excel workbooks, aur GRN defect photos store honge.",
            "  5. CI/CD & Monitoring: GitHub Actions se har push par automatic `pytest` run hoga, aur **Sentry + Prometheus/Grafana** par error tracking aur API latency monitor hogi.",
        ],
        accent="#DC2626",
        bg="#FFF7ED",
        tag="PRODUCTION ARCH",
    )

    b.close()
    return output_path


if __name__ == "__main__":
    p_docs = build_hinglish_viva_pdf(PROJECT_ROOT / "docs" / "Inventory_TQM_Viva_and_Hosting_Guide_Hinglish.pdf")
    p_root = build_hinglish_viva_pdf(PROJECT_ROOT / "Inventory_TQM_Viva_and_Hosting_Guide_Hinglish.pdf")
    print(f"Generated Hinglish PDF: {p_docs} ({p_docs.stat().st_size} bytes)")
    print(f"Root copy: {p_root.name} ({p_root.stat().st_size} bytes)")
