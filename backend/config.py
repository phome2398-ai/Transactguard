import os

def load_dotenv(filepath=None):
    """Load key-value pairs from .env into os.environ if not already present."""
    if filepath is None:
        base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
        filepath = os.path.join(base_dir, '.env')
    
    if os.path.exists(filepath):
        with open(filepath, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith('#') or '=' not in line:
                    continue
                k, v = line.split('=', 1)
                k = k.strip()
                v = v.strip().strip("'\"")
                if k not in os.environ:
                    os.environ[k] = v

load_dotenv()

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'default-academic-secret-key-1001')
    BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
    DB_NAME = os.environ.get('DB_NAME', 'transaction_alert_system.db')
    DATABASE_PATH = os.path.join(BASE_DIR, 'database', DB_NAME)
    
    # SMTP Alerting (PDR Section 16)
    SMTP_SERVER = os.environ.get('SMTP_SERVER', 'localhost')
    SMTP_PORT = int(os.environ.get('SMTP_PORT', 1025))
    SMTP_USERNAME = os.environ.get('SMTP_USERNAME', '')
    SMTP_PASSWORD = os.environ.get('SMTP_PASSWORD', '')
    SMTP_USE_TLS = os.environ.get('SMTP_USE_TLS', 'False').lower() in ('true', '1', 'yes')
    OFFICER_ALERT_EMAIL = os.environ.get('OFFICER_ALERT_EMAIL', 'officer@bank.com')
