"""Tests for TQM Defect Checksheet creation and resolution HTTP endpoints."""

from web_app import create_app


def test_create_and_resolve_defect_via_api():
    client = create_app().test_client()
    r_post = client.post(
        "/api/tqm/defects",
        json={
            "category": "Invalid Input",
            "description": "Test non-conformance from automated API test",
            "severity": "Low",
            "occurrence_count": 1,
            "corrective_action": "Regex validator guard",
        },
    )
    assert r_post.status_code == 201
    code = r_post.get_json()["defect"]["defect_code"]

    r_res = client.post(f"/api/tqm/defects/{code}/resolve", json={"corrective_action": "Closed after verification"})
    assert r_res.status_code == 200
    assert r_res.get_json()["success"] is True
