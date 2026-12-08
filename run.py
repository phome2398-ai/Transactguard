import os
import sys

# Ensure root directory is on the path
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from backend.app import create_app
from backend.config import Config
from backend.database import init_db

if __name__ == '__main__':
    # Initialize database if not already present
    if not os.path.exists(Config.DATABASE_PATH):
        print("Database not found. Initializing schema...")
        init_db()

    app = create_app()
    print("=" * 60)
    print(" Transaction Problem Detection and Alert System ")
    print(" 5th-Semester Academic Mini Project Prototype ")
    print("=" * 60)
    print(f" * Server running on: http://127.0.0.1:5000")
    print(f" * Officer login:     http://127.0.0.1:5000/officer/login")
    print(f" * User login:        http://127.0.0.1:5000/login")
    print("=" * 60)
    app.run(host='127.0.0.1', port=5000, debug=True, use_reloader=False)
