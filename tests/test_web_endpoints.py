"""Flask HTTP Integration Tests verifying Web UI, 10-Role Sessions, Vendor Sync APIs, and Excel Downloads."""

from web_app import create_app


class TestWebPortalHTTP:
    """Tests HTTP routes and HTML/Static asset availability from a real client perspective."""

    def test_html_and_static_assets_serve_cleanly(self):
        app = create_app()
        client = app.test_client()

        r_home = client.get("/")
        assert r_home.status_code == 200
        body = r_home.get_data(as_text=True)
        assert "INVENTORY MANAGEMENT SYSTEM" in body
        assert "screen-intro" in body
        assert "screen-auth" in body
        assert "screen-user-portal" in body
        assert "screen-vendor-portal" in body

        for asset in [
            "/static/css/rgb_glass.css",
            "/static/js/scene3d.js",
            "/static/js/intro_and_auth.js",
            "/static/js/user_workspace.js",
            "/static/js/vendor_workspace.js",
            "/static/js/tqm_qfd_hub.js",
        ]:
            resp = client.get(asset)
            assert resp.status_code == 200, f"Static asset failed: {asset}"

    def test_demo_roles_and_dual_portal_login_flow(self):
        app = create_app()
        client = app.test_client()

        r_demo = client.get("/api/auth/demo-users")
        assert r_demo.status_code == 200
        users = r_demo.get_json()["users"]
        assert len(users) == 10

        # Login as Vendor -> portal_type == 'vendor'
        r_v = client.post("/api/auth/login", json={"username": "vendor", "password": "vendor123"})
        assert r_v.status_code == 200
        assert r_v.get_json()["user"]["portal_type"] == "vendor"

        # Vendor fetches live user items
        r_feed = client.get("/api/vendor/feed")
        assert r_feed.status_code == 200
        assert r_feed.get_json()["kpis"]["synced_user_items"] >= 10

        # Logout and login as Quality Inspector -> portal_type == 'user'
        client.post("/api/auth/logout")
        r_q = client.post("/api/auth/login", json={"username": "quality", "password": "quality123"})
        assert r_q.status_code == 200
        assert r_q.get_json()["user"]["portal_type"] == "user"
        assert r_q.get_json()["user"]["default_section"] == "grn"

    def test_excel_download_endpoints_return_xlsx_attachments(self):
        app = create_app()
        client = app.test_client()

        for url in ["/api/exports/excel/stakeholders-voc", "/api/exports/excel/house-of-quality"]:
            r = client.get(url)
            assert r.status_code == 200
            assert "spreadsheetml.sheet" in r.content_type
            assert len(r.data) > 10_000

        r_pdf = client.get("/api/exports/pdf/viva-guide")
        assert r_pdf.status_code == 200
        assert "application/pdf" in r_pdf.content_type
        assert len(r_pdf.data) > 50_000

    def test_all_ten_role_credentials_succeed_over_http(self):
        app = create_app()
        client = app.test_client()
        users = client.get("/api/auth/demo-users").get_json()["users"]
        assert len(users) == 10
        for u in users:
            c = app.test_client()
            res = c.post("/api/auth/login", json={"username": u["username"], "password": u["password"]})
            assert res.status_code == 200, f"HTTP login failed for {u['role']}: {res.get_data(as_text=True)}"
            body = res.get_json()
            assert body["success"] is True
            assert body["user"]["portal_type"] == u["portal_type"]
