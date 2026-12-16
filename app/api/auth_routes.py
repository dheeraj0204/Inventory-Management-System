"""Authentication and 10-Role RBAC Flask Blueprint."""

from typing import Any, Dict
from flask import Blueprint, jsonify, request, session
from app.models.roles import list_all_roles_metadata
from app.services import auth_service

auth_bp = Blueprint("auth_bp", __name__)


def current_session_actor() -> str:
    """Returns formatted name/role of active session user for audit attribution."""
    u = session.get("user")
    if not u:
        return "System Operator"
    return f"{u.get('full_name') or u.get('username')} ({u.get('role', 'Staff')})"


@auth_bp.route("/api/auth/me", methods=["GET"])
def auth_me():
    user_data = session.get("user")
    return jsonify({
        "success": True,
        "authenticated": user_data is not None,
        "user": user_data,
    })


@auth_bp.route("/api/auth/roles", methods=["GET"])
def auth_roles():
    roles = list_all_roles_metadata()
    return jsonify({"success": True, "count": len(roles), "roles": roles})


@auth_bp.route("/api/auth/demo-users", methods=["GET"])
def auth_demo_users():
    roles = list_all_roles_metadata()
    demo_users = [
        {
            "role": r["code"],
            "display_role": r["display_name"],
            "portal_type": r["portal_type"],
            "department": r["department"],
            "badge_color": r["badge_color"],
            "default_section": r["default_section"],
            "username": r["demo_username"],
            "password": r["demo_password"],
            "full_name": r["demo_full_name"],
            "desc": r["description"],
        }
        for r in roles
    ]
    return jsonify({"success": True, "count": len(demo_users), "users": demo_users})


@auth_bp.route("/api/auth/login", methods=["POST"])
def auth_login():
    payload: Dict[str, Any] = request.get_json(silent=True) or {}
    username = str(payload.get("username", "")).strip()
    password = str(payload.get("password", ""))

    success, message, user = auth_service.authenticate(username, password)
    if not success or not user:
        return jsonify({"success": False, "message": message}), 401

    user_dict = user.to_dict()
    session["user"] = user_dict
    return jsonify({"success": True, "message": message, "user": user_dict})


@auth_bp.route("/api/auth/register", methods=["POST"])
def auth_register():
    payload: Dict[str, Any] = request.get_json(silent=True) or {}
    username = str(payload.get("username", "")).strip()
    password = str(payload.get("password", ""))
    full_name = str(payload.get("full_name", "")).strip()
    email = str(payload.get("email", "")).strip() or None
    role = str(payload.get("role", "Staff")).strip()

    success, message, user = auth_service.register_user(
        username=username,
        password=password,
        full_name=full_name,
        email=email,
        role=role,
    )
    if not success or not user:
        return jsonify({"success": False, "message": message}), 400

    user_dict = user.to_dict()
    session["user"] = user_dict
    return jsonify({"success": True, "message": message, "user": user_dict})


@auth_bp.route("/api/auth/logout", methods=["POST"])
def auth_logout():
    auth_service.logout()
    session.pop("user", None)
    return jsonify({"success": True, "message": "Logged out successfully."})


@auth_bp.route("/api/auth/users", methods=["GET"])
def auth_list_users():
    users = [u.to_dict() for u in auth_service.get_all_users()]
    return jsonify({"success": True, "count": len(users), "users": users})
