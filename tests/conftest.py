import os
import tempfile
import pytest
from werkzeug.security import generate_password_hash
from backend.app import create_app
from backend.database import init_db, execute

@pytest.fixture
def app():
    """Create and configure a new test app instance with isolated SQLite database."""
    db_fd, db_path = tempfile.mkstemp(suffix='.db')
    
    test_config = {
        'TESTING': True,
        'DATABASE_PATH': db_path,
        'SECRET_KEY': 'test-secret-key-1001',
        'WTF_CSRF_ENABLED': False,
        'SMTP_SERVER': 'localhost',
        'SMTP_PORT': 1025,
        'OFFICER_ALERT_EMAIL': 'officer@bank.com'
    }

    app = create_app(test_config=test_config)

    with app.app_context():
        schema_path = os.path.join(os.path.dirname(__file__), '..', 'database', 'schema.sql')
        init_db(schema_path=schema_path, db_path=db_path)

        # Seed base test users
        execute("""
            INSERT INTO users (user_id, name, email, phone, password_hash)
            VALUES (?, ?, ?, ?, ?);
        """, ('U001', 'Alice Smith', 'alice@example.com', '+91 9876543210', generate_password_hash('Alice@123')))

        execute("""
            INSERT INTO users (user_id, name, email, phone, password_hash)
            VALUES (?, ?, ?, ?, ?);
        """, ('U002', 'Bob Johnson', 'bob@example.com', '+91 9123456780', generate_password_hash('Bob@123')))

        execute("""
            INSERT INTO officers (officer_id, name, email, institution, password_hash)
            VALUES (?, ?, ?, ?, ?);
        """, ('OFF001', 'Officer Sharma', 'officer@bank.com', 'Central Bank Academic Portal', generate_password_hash('Officer@123')))

        # Yield app while staying in app context so all database calls resolve to test db_path
        yield app

    os.close(db_fd)
    if os.path.exists(db_path):
        try:
            os.unlink(db_path)
        except OSError:
            pass

@pytest.fixture
def client(app):
    """A test client for the app."""
    return app.test_client()

@pytest.fixture
def runner(app):
    """A test runner for the app's Click commands."""
    return app.test_cli_runner()
