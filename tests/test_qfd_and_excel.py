"""Tests verifying 10-role 24-VoC mapping, QFD House of Quality ratings math, benchmarks, and Excel exports."""

import zipfile
from pathlib import Path
from app.services.excel_export_service import (
    generate_house_of_quality_workbook,
    generate_stakeholder_voc_workbook,
)


class TestQFDAndExcelWorkbooks:
    """Verifies VoC coverage (>=2 per role, >=24 total), HoQ SUMPRODUCT scores, and .xlsx structure."""

    def test_ten_roles_each_have_at_least_two_voc_entries(self, test_qfd_service):
        data = test_qfd_service.get_stakeholders_and_voc()
        assert data["total_roles"] == 10
        assert data["total_voc_count"] >= 24
        for r in data["roles"]:
            assert r["voc_count"] >= 2, f"Role {r['code']} has fewer than 2 VoC entries"

    def test_house_of_quality_ratings_and_competitor_benchmark(self, test_qfd_service):
        hoq = test_qfd_service.compute_house_of_quality()
        assert hoq["summary"]["total_whats_voc"] >= 24
        assert hoq["summary"]["total_hows_metrics"] == 12

        rel_total = sum(h["relative_importance_pct"] for h in hoq["hows"])
        assert 99.5 <= rel_total <= 100.5

        ranks = sorted(h["priority_rank"] for h in hoq["hows"])
        assert ranks == list(range(1, 13))

        # Verify 6 competitor platforms ranked properly
        comps = hoq["competitor_summary"]
        assert len(comps) == 6
        assert comps[0]["key"] == "Our_IMS_v2"
        assert comps[0]["market_rank"] == 1

    def test_stakeholder_and_hoq_excel_workbooks_generate_valid_openxml(self, tmp_path: Path):
        f_voc = generate_stakeholder_voc_workbook(tmp_path / "Stakeholders_VoC.xlsx")
        f_hoq = generate_house_of_quality_workbook(tmp_path / "House_of_Quality.xlsx")

        assert f_voc.exists() and f_voc.stat().st_size > 10_000
        assert f_hoq.exists() and f_hoq.stat().st_size > 15_000

        with zipfile.ZipFile(f_voc, "r") as z1:
            sheets1 = [n for n in z1.namelist() if n.startswith("xl/worksheets/sheet")]
            assert len(sheets1) == 6

        with zipfile.ZipFile(f_hoq, "r") as z2:
            sheets2 = [n for n in z2.namelist() if n.startswith("xl/worksheets/sheet")]
            charts2 = [n for n in z2.namelist() if n.startswith("xl/charts/chart")]
            assert len(sheets2) == 4
            assert len(charts2) == 2
