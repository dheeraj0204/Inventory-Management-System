"""Web application entry point registering modular 10-role ERP, Vendor Sync, and QFD Blueprints."""

import os
import secrets
from flask import Flask, jsonify, render_template
from app.api.auth_routes import auth_bp
from app.api.catalog_routes import catalog_bp
from app.api.erp_routes import erp_bp
from app.api.tqm_qfd_routes import tqm_qfd_bp
from app.api.vendor_routes import vendor_bp
from app.config import (
    ALLOWED_CATEGORIES,
    APP_TITLE,
    QUALITY_GOAL,
    STOCK_ADJUSTMENT_REASONS,
    VERSION,
    WAREHOUSE_BINS,
)
from app.database import initialize_database
from app.models.roles import list_all_roles_metadata


def _load_or_create_secret_key() -> str:
    """Persists the session signing key under DATA_DIR so logins survive restarts/redeploys."""
    env_key = os.environ.get("SECRET_KEY")
    if env_key:
        return env_key
    from app.config import DATA_DIR
    key_file = DATA_DIR / ".flask_secret_key"
    try:
        if key_file.exists():
            existing = key_file.read_text(encoding="utf-8").strip()
            if existing:
                return existing
        new_key = secrets.token_hex(32)
        key_file.write_text(new_key, encoding="utf-8")
        return new_key
    except OSError:
        return secrets.token_hex(32)


def create_app() -> Flask:
    """Creates and configures the modular Flask web application."""
    initialize_database()

    app = Flask(__name__, template_folder="templates", static_folder="static")
    app.secret_key = _load_or_create_secret_key()
    app.config["SEND_FILE_MAX_AGE_DEFAULT"] = 0
    app.url_map.strict_slashes = False

    # Register modular API blueprints
    app.register_blueprint(auth_bp)
    app.register_blueprint(catalog_bp)
    app.register_blueprint(erp_bp)
    app.register_blueprint(vendor_bp)
    app.register_blueprint(tqm_qfd_bp)

    @app.route("/api/health", methods=["GET"])
    def health():
        return jsonify({"success": True, "status": "ok", "version": VERSION, "roles": 10})

    @app.route("/")
    def index():
        return render_template(
            "index.html",
            app_title=APP_TITLE,
            version=VERSION,
            asset_v="2.0.4",
            quality_goal=QUALITY_GOAL,
            allowed_categories=ALLOWED_CATEGORIES,
            adjustment_reasons=STOCK_ADJUSTMENT_REASONS,
            warehouse_bins=WAREHOUSE_BINS,
            roles_metadata=list_all_roles_metadata(),
        )

    return app


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8080))
    application = create_app()
    application.run(host="0.0.0.0", port=port, debug=False)
