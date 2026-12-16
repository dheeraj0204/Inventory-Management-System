"""Tests verifying House of Quality Technical Correlation Roof and HOW identifiers."""

from app.services.qfd_service import HOQ_ROOF_CORRELATIONS, HOW_METRICS


def test_roof_correlation_pairs_reference_valid_how_ids():
    valid_ids = {h["how_id"] for h in HOW_METRICS}
    assert len(HOQ_ROOF_CORRELATIONS) >= 8
    for entry in HOQ_ROOF_CORRELATIONS:
        a, b = entry["pair"]
        assert a in valid_ids and b in valid_ids
        assert a != b
        assert entry["corr"] in ("++", "+", "-", "--")
