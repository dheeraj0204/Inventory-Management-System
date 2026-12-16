"""CLI utility to generate Stakeholder VoC and House of Quality QFD Excel workbooks."""

from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.services.excel_export_service import (
    generate_house_of_quality_workbook,
    generate_stakeholder_voc_workbook,
)


def main() -> None:
    docs_dir = PROJECT_ROOT / "docs"
    docs_dir.mkdir(parents=True, exist_ok=True)

    f1_docs = generate_stakeholder_voc_workbook(docs_dir / "Stakeholders_Roles_and_VoC_Matrix.xlsx")
    f2_docs = generate_house_of_quality_workbook(docs_dir / "House_of_Quality_QFD_Benchmark.xlsx")

    # Also place clean copies at project root for immediate user access
    f1_root = generate_stakeholder_voc_workbook(PROJECT_ROOT / "Stakeholders_Roles_and_VoC_Matrix.xlsx")
    f2_root = generate_house_of_quality_workbook(PROJECT_ROOT / "House_of_Quality_QFD_Benchmark.xlsx")

    print(f"Generated: {f1_docs} ({f1_docs.stat().st_size} bytes)")
    print(f"Generated: {f2_docs} ({f2_docs.stat().st_size} bytes)")
    print(f"Generated: {f1_root.name} & {f2_root.name} at project root")


if __name__ == "__main__":
    main()
