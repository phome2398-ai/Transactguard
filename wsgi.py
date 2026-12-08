import os
import sys

# Ensure project root is in python path
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from backend.app import create_app
from backend.database import init_db
from backend.config import Config

# Initialize database if not exists
if not os.path.exists(Config.DATABASE_PATH):
    init_db()

app = create_app()

if __name__ == '__main__':
    app.run()
