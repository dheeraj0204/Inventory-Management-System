"""Application configuration constants and environment paths."""

import os
from pathlib import Path

# Base Paths
APP_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = APP_DIR.parent
DATA_DIR = Path(os.environ.get("DATA_DIR", PROJECT_ROOT / "data"))
LOGS_DIR = DATA_DIR / "logs" if "DATA_DIR" in os.environ else PROJECT_ROOT / "logs"

# Ensure runtime directories exist
DATA_DIR.mkdir(parents=True, exist_ok=True)
LOGS_DIR.mkdir(parents=True, exist_ok=True)

# Database & Log paths
DEFAULT_DB_PATH = DATA_DIR / "inventory_tqm.db"
LOG_FILE_PATH = LOGS_DIR / "app.log"

# Application Metadata
APP_TITLE = "Inventory Management System"
STUDENT_NAME = ""
COURSE_NAME = ""
ACADEMIC_SESSION = "2026–27"
QUALITY_GOAL = "Data Accuracy & Inventory Control"
VERSION = "2.0.0"

# Controlled Warehouse Storage Bins (Multi-Zone Location Management)
WAREHOUSE_BINS = [
    "WH-A-01 (Main Electronics Bay)",
    "WH-A-02 (Precision Instruments)",
    "WH-B-01 (Heavy Furniture & Racks)",
    "WH-B-02 (Stationery & Consumables)",
    "WH-C-01 (Raw Materials Bulk Zone)",
    "WH-C-02 (Accessories & Spare Parts)",
    "QA-HOLD-01 (GRN Inspection Bay)",
    "QUAR-Z-99 (Quarantine & Write-Off)",
]

# Controlled Dropdown Categories (Q07 Feature 2)
ALLOWED_CATEGORIES = [
    "Electronics",
    "Stationery",
    "Furniture",
    "Accessories",
    "Raw Materials",
    "Other",
]

# Standard Adjustment Reasons
STOCK_ADJUSTMENT_REASONS = [
    "Stock Count Audit Correction",
    "Damaged Goods Write-off",
    "Customer Return Inward",
    "Supplier Restock Inward",
    "Internal Department Issue",
    "Other Correction",
]

# TQM Configuration
DEFECT_CATEGORIES = [
    "Invalid Input",
    "Duplicate Identifier",
    "Incorrect Category",
    "Stock Mismatch",
    "Search Failure",
    "Database Error",
]

DEFECT_SEVERITIES = [
    "Low",
    "Medium",
    "High",
    "Critical",
]

DEFECT_STATUSES = [
    "Open",
    "Under Review",
    "Resolved",
]

PDCA_STAGES = [
    "PLAN",
    "DO",
    "CHECK",
    "ACT",
]

PDCA_STATUSES = [
    "Planned",
    "In Progress",
    "Completed",
    "Needs Revision",
]

# UI Design System Constants
WINDOW_WIDTH = 1280
WINDOW_HEIGHT = 800
MIN_WINDOW_WIDTH = 1100
MIN_WINDOW_HEIGHT = 700
