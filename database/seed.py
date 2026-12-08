import os
import sys
from datetime import datetime, timedelta
from werkzeug.security import generate_password_hash

# Ensure project root is in python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from backend.config import Config
from backend.database import init_db, execute, query_one

def seed_database():
    """Seed the database with 1 officer, 2 users, and transactions covering every status."""
    print("Initializing database schema...")
    init_db()

    # Clear existing data if any
    tables = ['status_history', 'notifications', 'tickets', 'transactions', 'officers', 'users']
    for table in tables:
        execute(f"DELETE FROM {table};")

    print("Seeding Users...")
    users = [
        ('U001', 'Alice Smith', 'alice@example.com', '+91 9876543210', generate_password_hash('Alice@123')),
        ('U002', 'Bob Johnson', 'bob@example.com', '+91 9123456780', generate_password_hash('Bob@123')),
    ]
    for user in users:
        execute("""
            INSERT INTO users (user_id, name, email, phone, password_hash)
            VALUES (?, ?, ?, ?, ?);
        """, user)

    print("Seeding Officer...")
    officers = [
        ('OFF001', 'Officer Sharma', 'officer@bank.com', 'Central Bank / Academic Portal', generate_password_hash('Officer@123'))
    ]
    for officer in officers:
        execute("""
            INSERT INTO officers (officer_id, name, email, institution, password_hash)
            VALUES (?, ?, ?, ?, ?);
        """, officer)

    now = datetime.now()

    print("Seeding Sample Transactions covering all statuses...")
    # 1. Successful
    execute("""
        INSERT INTO transactions (transaction_id, user_id, amount, institution, date_time, status, error_type, reference_code)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?);
    """, ('TXN1001', 'U001', 500.00, 'ABC College', now - timedelta(days=2), 'Successful', None, 'SIM-10001'))

    # 2. Pending
    execute("""
        INSERT INTO transactions (transaction_id, user_id, amount, institution, date_time, status, error_type, reference_code)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?);
    """, ('TXN1002', 'U001', 1200.00, 'ABC College Exam Cell', now - timedelta(hours=5), 'Pending', 'Pending', 'SIM-10002'))

    # 3. Failed
    execute("""
        INSERT INTO transactions (transaction_id, user_id, amount, institution, date_time, status, error_type, reference_code)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?);
    """, ('TXN1003', 'U001', 750.00, 'Hostel Mess Portal', now - timedelta(hours=3), 'Failed', 'Failed', 'SIM-10003'))

    # 4. Network Error
    execute("""
        INSERT INTO transactions (transaction_id, user_id, amount, institution, date_time, status, error_type, reference_code)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?);
    """, ('TXN1004', 'U002', 2500.00, 'State Electricity Board', now - timedelta(hours=8), 'Network Error', 'Network Error', 'SIM-10004'))

    # 5. Technical Error
    execute("""
        INSERT INTO transactions (transaction_id, user_id, amount, institution, date_time, status, error_type, reference_code)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?);
    """, ('TXN1005', 'U002', 300.00, 'Campus Bookstore', now - timedelta(days=1), 'Technical Error', 'Technical Error', 'SIM-10005'))

    # 6. Incorrect Beneficiary / Discrepancy
    execute("""
        INSERT INTO transactions (transaction_id, user_id, amount, institution, date_time, status, error_type, reference_code)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?);
    """, ('TXN1006', 'U001', 4500.00, 'Tuition Fee Account', now - timedelta(minutes=45), 'Incorrect Beneficiary', 'Discrepancy Report', 'SIM-10006'))

    print("Seeding Support Tickets for Problem Transactions...")
    # TKT1001 for TXN1002 (Pending) -> Under Investigation
    execute("""
        INSERT INTO tickets (ticket_id, transaction_id, user_id, problem, priority, status, officer_id, remarks, created_at, updated_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
    """, ('TKT1001', 'TXN1002', 'U001', 'Payment Pending: Transaction has not reached a final state', 'Normal', 'Under Investigation', 'OFF001', 'Checking transaction reference with payment gateway switch.', now - timedelta(hours=5), now - timedelta(hours=2)))

    # TKT1002 for TXN1003 (Failed) -> New
    execute("""
        INSERT INTO tickets (ticket_id, transaction_id, user_id, problem, priority, status, officer_id, remarks, created_at, updated_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
    """, ('TKT1002', 'TXN1003', 'U001', 'Payment Failed: Transaction was not completed', 'Normal', 'New', None, 'Awaiting officer review.', now - timedelta(hours=3), now - timedelta(hours=3)))

    # TKT1003 for TXN1004 (Network Error) -> Requires Bank Action
    execute("""
        INSERT INTO tickets (ticket_id, transaction_id, user_id, problem, priority, status, officer_id, remarks, created_at, updated_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
    """, ('TKT1003', 'TXN1004', 'U002', 'Network Error: Service connection failed during handshake', 'High', 'Requires Bank Action', 'OFF001', 'Escalated to partner bank switch provider for packet trace.', now - timedelta(hours=8), now - timedelta(hours=4)))

    # TKT1004 for TXN1005 (Technical Error) -> Resolved
    execute("""
        INSERT INTO tickets (ticket_id, transaction_id, user_id, problem, priority, status, officer_id, remarks, created_at, updated_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
    """, ('TKT1004', 'TXN1005', 'U002', 'Technical Error: Application or service processing error', 'Normal', 'Resolved', 'OFF001', 'Reconciliation complete. Amount refunded to source account.', now - timedelta(days=1), now - timedelta(hours=1)))

    # TKT1005 for TXN1006 (Incorrect Beneficiary) -> New
    execute("""
        INSERT INTO tickets (ticket_id, transaction_id, user_id, problem, priority, status, officer_id, remarks, created_at, updated_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
    """, ('TKT1005', 'TXN1006', 'U001', 'Discrepancy Report: User reported money transferred to unexpected account', 'High', 'New', None, 'Flagged for priority discrepancy investigation.', now - timedelta(minutes=45), now - timedelta(minutes=45)))

    print("Seeding Status History audit trail...")
    # For TKT1001: New -> Under Investigation
    execute("""
        INSERT INTO status_history (ticket_id, old_status, new_status, changed_by, changed_at)
        VALUES (?, ?, ?, ?, ?);
    """, ('TKT1001', 'New', 'Under Investigation', 'Officer Sharma (OFF001)', now - timedelta(hours=2)))

    # For TKT1003: New -> Under Investigation -> Requires Bank Action
    execute("""
        INSERT INTO status_history (ticket_id, old_status, new_status, changed_by, changed_at)
        VALUES (?, ?, ?, ?, ?);
    """, ('TKT1003', 'New', 'Under Investigation', 'Officer Sharma (OFF001)', now - timedelta(hours=6)))
    execute("""
        INSERT INTO status_history (ticket_id, old_status, new_status, changed_by, changed_at)
        VALUES (?, ?, ?, ?, ?);
    """, ('TKT1003', 'Under Investigation', 'Requires Bank Action', 'Officer Sharma (OFF001)', now - timedelta(hours=4)))

    # For TKT1004: New -> Under Investigation -> Resolved
    execute("""
        INSERT INTO status_history (ticket_id, old_status, new_status, changed_by, changed_at)
        VALUES (?, ?, ?, ?, ?);
    """, ('TKT1004', 'New', 'Under Investigation', 'Officer Sharma (OFF001)', now - timedelta(hours=12)))
    execute("""
        INSERT INTO status_history (ticket_id, old_status, new_status, changed_by, changed_at)
        VALUES (?, ?, ?, ?, ?);
    """, ('TKT1004', 'Under Investigation', 'Resolved', 'Officer Sharma (OFF001)', now - timedelta(hours=1)))

    print("Seeding Notifications...")
    notifications = [
        ('U001', 'TKT1001', 'Problem detected on transaction TXN1002 (Pending). Ticket TKT1001 has been automatically generated.', 'in_app', now - timedelta(hours=5), 1),
        ('U001', 'TKT1002', 'Problem detected on transaction TXN1003 (Failed). Ticket TKT1002 has been automatically generated.', 'in_app', now - timedelta(hours=3), 0),
        ('U002', 'TKT1003', 'Problem detected on transaction TXN1004 (Network Error). Ticket TKT1003 has been automatically generated.', 'in_app', now - timedelta(hours=8), 1),
        ('U002', 'TKT1004', 'Problem detected on transaction TXN1005 (Technical Error). Ticket TKT1004 has been automatically generated.', 'in_app', now - timedelta(days=1), 1),
        ('U002', 'TKT1004', 'Your complaint TKT1004 has been Resolved: Reconciliation complete. Amount refunded to source account.', 'in_app', now - timedelta(hours=1), 0),
        ('U001', 'TKT1005', 'Problem detected on transaction TXN1006 (Incorrect Beneficiary). Ticket TKT1005 has been automatically generated.', 'in_app', now - timedelta(minutes=45), 0),
    ]
    for notif in notifications:
        execute("""
            INSERT INTO notifications (user_id, ticket_id, message, channel, sent_at, read_status)
            VALUES (?, ?, ?, ?, ?, ?);
        """, notif)

    print("Database successfully seeded with 1 officer, 2 users, and 6 sample transactions across all statuses!")

if __name__ == '__main__':
    seed_database()
