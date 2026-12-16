"""Tests verifying all 10 implemented stakeholder roles, RBAC permissions, and portal routing."""

import pytest
from app.models.roles import (
    ALLOWED_ROLES,
    ROLE_DEFINITIONS,
    get_portal_for_role,
    has_permission,
    list_all_roles_metadata,
)


class TestTenRoleRBAC:
    """Verifies 10 distinct stakeholder roles, demo login accounts, and portal isolation."""

    def test_at_least_ten_implemented_roles_exist(self):
        assert len(ALLOWED_ROLES) == 10
        meta = list_all_roles_metadata()
        assert len(meta) == 10

    @pytest.mark.parametrize("role_code", list(ROLE_DEFINITIONS.keys()))
    def test_every_seeded_role_authenticates(self, test_auth_service, role_code):
        rdef = ROLE_DEFINITIONS[role_code]
        ok, msg, user = test_auth_service.authenticate(rdef.demo_username, rdef.demo_password)
        assert ok is True, f"Role {role_code} failed authentication: {msg}"
        assert user is not None
        assert user.role == role_code
        d = user.to_dict()
        assert d["portal_type"] in ("user", "vendor")

    def test_vendor_routes_to_vendor_portal_and_ops_to_user_portal(self):
        assert get_portal_for_role("Vendor") == "vendor"
        for ops_role in ("Admin", "Manager", "Procurement_Officer", "Quality_Inspector", "Warehouse_Supervisor", "Dispatch_Coordinator", "Stock_Auditor", "Finance_Analyst", "Staff"):
            assert get_portal_for_role(ops_role) == "user"

    def test_granular_role_permissions(self):
        assert has_permission("Procurement_Officer", "po_manage") is True
        assert has_permission("Procurement_Officer", "grn_inspect") is False
        assert has_permission("Quality_Inspector", "grn_inspect") is True
        assert has_permission("Vendor", "vendor_portal") is True
        assert has_permission("Staff", "catalog_delete") is False
        assert has_permission("Admin", "catalog_delete") is True

    @pytest.mark.parametrize("role_code", ["Procurement_Officer", "Quality_Inspector", "Vendor", "Stock_Auditor", "Finance_Analyst"])
    def test_register_custom_account_for_specialized_roles(self, test_auth_service, role_code):
        uname = f"custom_{role_code.lower()}"
        ok, msg, user = test_auth_service.register_user(
            username=uname,
            password="StrongPass123",
            full_name=f"Test {role_code}",
            role=role_code,
        )
        assert ok is True, msg
        assert user.role == role_code
