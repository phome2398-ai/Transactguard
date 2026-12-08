import os
import sys

# Ensure project root is in python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from flask import Flask, render_template, jsonify
from backend.config import Config
from backend.database import close_db, init_db

def create_app(test_config=None):
    """Application factory for Transaction Problem Detection and Alert System."""
    app = Flask(
        __name__,
        template_folder=os.path.join(Config.BASE_DIR, 'frontend', 'templates'),
        static_folder=os.path.join(Config.BASE_DIR, 'frontend', 'static')
    )

    app.config.from_object(Config)

    if test_config:
        app.config.update(test_config)

    # Register teardown function to clean up database connections
    app.teardown_appcontext(close_db)

    # Custom Jinja2 template filters
    @app.template_filter('status_badge')
    def status_badge_filter(status):
        status_map = {
            'Successful': 'badge-success',
            'Pending': 'badge-warning',
            'Failed': 'badge-danger',
            'Network Error': 'badge-danger',
            'Technical Error': 'badge-warning',
            'Incorrect Beneficiary': 'badge-purple',
            'New': 'badge-info',
            'Under Investigation': 'badge-warning',
            'Requires Bank Action': 'badge-orange',
            'Resolved': 'badge-success'
        }
        return status_map.get(status, 'badge-secondary')

    @app.template_filter('datetime_format')
    def datetime_format_filter(value):
        if not value:
            return ""
        if isinstance(value, str):
            # Try to trim ISO string to readable
            try:
                dt_part = value.replace('T', ' ').split('.')[0]
                return dt_part[:16]
            except Exception:
                return value
        try:
            return value.strftime('%Y-%m-%d %H:%M')
        except Exception:
            return str(value)

    # Register Blueprints
    from backend.routes.auth_routes import auth_bp
    from backend.routes.user_routes import user_bp
    from backend.routes.transaction_routes import transaction_bp
    from backend.routes.ticket_routes import ticket_bp
    from backend.routes.officer_routes import officer_bp
    from backend.routes.notification_routes import notification_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(user_bp)
    app.register_blueprint(transaction_bp)
    app.register_blueprint(ticket_bp)
    app.register_blueprint(officer_bp)
    app.register_blueprint(notification_bp)

    # Error Handlers
    @app.errorhandler(404)
    def not_found_error(error):
        return render_template('base.html', page_title="Not Found", error_msg="The requested page or endpoint does not exist."), 404

    @app.errorhandler(500)
    def internal_error(error):
        return render_template('base.html', page_title="Server Error", error_msg="An internal server error occurred."), 500

    return app

if __name__ == '__main__':
    # Initialize DB if not exists
    if not os.path.exists(Config.DATABASE_PATH):
        init_db()
    
    app = create_app()
    print(f"Starting Transaction Problem Detection & Alert System on http://127.0.0.1:5000 ...")
    app.run(host='127.0.0.1', port=5000, debug=True, use_reloader=False)
