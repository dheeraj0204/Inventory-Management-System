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


def create_app() -> Flask:
    """Creates and configures the modular Flask web application."""
    initialize_database()

    app = Flask(__name__, template_folder="templates", static_folder="static")
    app.secret_key = os.environ.get("SECRET_KEY", secrets.token_hex(32))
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
