import json
from unittest.mock import patch
from backend.database import query_one, query_all

def login_user(client, email="alice@example.com", password="Alice@123"):
    """Helper to authenticate a standard user."""
    return client.post('/login', json={"email": email, "password": password})

def login_officer(client, email="officer@bank.com", password="Officer@123"):
    """Helper to authenticate an officer."""
    return client.post('/officer/login', json={"email": email, "password": password})

# ==============================================================================
# PDR SECTION 23 - TEST SCENARIOS
# ==============================================================================

def test_scenario_1_successful_transaction(client):
    """
    PDR Scenario 1: Successful transaction
    Expected: Shows successful status; no complaint ticket is required.
    """
    login_user(client)
    res = client.post('/transactions', json={
        "amount": 500.0,
        "institution": "ABC College",
        "simulated_outcome": "Successful"
    })
    assert res.status_code == 201
    data = res.get_json()
    assert data['status'] == 'Successful'
    assert data['amount'] == 500.0
    assert data['ticket'] is None

    # Check database: transaction exists, no ticket created for this transaction
    txn_id = data['transaction_id']
    txn_row = query_one("SELECT * FROM transactions WHERE transaction_id = ?;", (txn_id,))
    assert txn_row is not None
    assert txn_row['status'] == 'Successful'

    ticket_row = query_one("SELECT * FROM tickets WHERE transaction_id = ?;", (txn_id,))
    assert ticket_row is None

def test_scenario_2_pending_transaction(client):
    """
    PDR Scenario 2: Pending transaction
    Expected: Shows pending issue and creates a ticket.
    """
    login_user(client)
    res = client.post('/transactions', json={
        "amount": 1200.0,
        "institution": "ABC College Exam Cell",
        "simulated_outcome": "Pending"
    })
    assert res.status_code == 201
    data = res.get_json()
    assert data['status'] == 'Pending'
    assert data['ticket'] is not None

    ticket_id = data['ticket']['ticket_id']
    assert ticket_id.startswith('TKT')
    assert data['ticket']['status'] == 'New'
    assert 'Pending' in data['ticket']['problem']

    # Verify in DB
    ticket_row = query_one("SELECT * FROM tickets WHERE ticket_id = ?;", (ticket_id,))
    assert ticket_row is not None
    assert ticket_row['status'] == 'New'

    # Verify in-app notification created
    notif = query_one("SELECT * FROM notifications WHERE ticket_id = ? AND channel = 'in_app';", (ticket_id,))
    assert notif is not None
    assert 'Pending' in notif['message']

def test_scenario_3_failed_transaction(client):
    """
    PDR Scenario 3: Failed transaction
    Expected: Creates a ticket with Failed category.
    """
    login_user(client)
    res = client.post('/transactions', json={
        "amount": 750.0,
        "institution": "Hostel Mess Portal",
        "simulated_outcome": "Failed"
    })
    assert res.status_code == 201
    data = res.get_json()
    assert data['status'] == 'Failed'
    assert data['error_type'] == 'Failed'
    assert data['ticket'] is not None
    assert 'Failed' in data['ticket']['problem']

def test_scenario_4_network_error(client):
    """
    PDR Scenario 4: Network error
    Expected: Creates a ticket with Network Error category.
    """
    login_user(client)
    res = client.post('/transactions', json={
        "amount": 2500.0,
        "institution": "State Electricity Board",
        "simulated_outcome": "Network Error"
    })
    assert res.status_code == 201
    data = res.get_json()
    assert data['status'] == 'Network Error'
    assert data['error_type'] == 'Network Error'
    assert data['ticket'] is not None
    assert 'Network Error' in data['ticket']['problem']
    assert data['ticket']['priority'] == 'High'

def test_scenario_5_technical_error(client):
    """
    PDR Scenario 5: Technical error
    Expected: Creates a ticket with Technical Error category.
    """
    login_user(client)
    res = client.post('/transactions', json={
        "amount": 300.0,
        "institution": "Campus Bookstore",
        "simulated_outcome": "Technical Error"
    })
    assert res.status_code == 201
    data = res.get_json()
    assert data['status'] == 'Technical Error'
    assert data['error_type'] == 'Technical Error'
    assert data['ticket'] is not None
    assert 'Technical Error' in data['ticket']['problem']

def test_scenario_6_incorrect_beneficiary_reported(client):
    """
    PDR Scenario 6: Incorrect beneficiary reported
    Expected: Creates a discrepancy complaint for investigation.
    """
    login_user(client)
    res = client.post('/transactions', json={
        "amount": 4500.0,
        "institution": "Tuition Fee Account",
        "simulated_outcome": "Successful",
        "is_incorrect_beneficiary": True,
        "discrepancy_notes": "Money transferred to unexpected account 9988776655"
    })
    assert res.status_code == 201
    data = res.get_json()
    assert data['status'] == 'Incorrect Beneficiary'
    assert data['error_type'] == 'Discrepancy Report'
    assert data['ticket'] is not None
    assert 'unexpected account' in data['ticket']['problem']
    assert data['ticket']['priority'] == 'High'

def test_scenario_7_officer_updates_status(client):
    """
    PDR Scenario 7: Officer updates status
    Expected: User sees the latest status and remarks. Audit history recorded; resolution notification sent.
    """
    # 1. User Alice creates problem transaction
    login_user(client)
    txn_res = client.post('/transactions', json={
        "amount": 1000.0,
        "institution": "Library Fine Counter",
        "simulated_outcome": "Technical Error"
    })
    ticket_id = txn_res.get_json()['ticket']['ticket_id']

    # 2. Officer logs in and investigates
    login_officer(client)
    upd1 = client.post(f'/tickets/{ticket_id}', json={
        "status": "Under Investigation",
        "remarks": "Investigating server logs and transaction switch.",
        "priority": "Normal"
    })
    assert upd1.status_code == 200
    assert upd1.get_json()['new_status'] == 'Under Investigation'

    # Officer marks as Resolved
    upd2 = client.post(f'/tickets/{ticket_id}', json={
        "status": "Resolved",
        "remarks": "Issue resolved. Ledger reconciled and funds refunded.",
        "priority": "Normal"
    })
    assert upd2.status_code == 200
    assert upd2.get_json()['new_status'] == 'Resolved'

    # 3. User Alice logs back in and checks updated status & history
    login_user(client)
    tkt_res = client.get(f'/tickets/{ticket_id}', headers={'Accept': 'application/json'})
    assert tkt_res.status_code == 200
    tkt_data = tkt_res.get_json()
    assert tkt_data['ticket']['status'] == 'Resolved'
    assert 'Ledger reconciled' in tkt_data['ticket']['remarks']

    # Check status history audit trail
    history = tkt_data['history']
    assert len(history) >= 2
    statuses = [(h['old_status'], h['new_status']) for h in history]
    assert ('New', 'Under Investigation') in statuses
    assert ('Under Investigation', 'Resolved') in statuses

    # Check that user received a resolution notification
    notifs = client.get('/notifications', headers={'Accept': 'application/json'}).get_json()
    resolved_notifs = [n for n in notifs['notifications'] if ticket_id in n['message'] and 'Resolved' in n['message']]
    assert len(resolved_notifs) > 0

def test_scenario_8_email_failure(client):
    """
    PDR Scenario 8: Email failure
    Expected: Ticket remains stored; notification failure can be recorded for handling.
    """
    login_user(client)

    # Force smtplib.SMTP to raise an exception simulating network or SMTP server outage
    with patch('smtplib.SMTP', side_effect=OSError("SMTP server connection timed out")):
        res = client.post('/transactions', json={
            "amount": 900.0,
            "institution": "Sports Complex Fee",
            "simulated_outcome": "Network Error"
        })
        assert res.status_code == 201
        data = res.get_json()
        
        # Ticket must remain safely stored!
        ticket_id = data['ticket']['ticket_id']
        assert ticket_id is not None
        ticket_row = query_one("SELECT * FROM tickets WHERE ticket_id = ?;", (ticket_id,))
        assert ticket_row is not None
        assert ticket_row['status'] == 'New'

        # Notification failure recorded in notifications table
        failed_notif = query_one("SELECT * FROM notifications WHERE ticket_id = ? AND channel = 'email_failed';", (ticket_id,))
        assert failed_notif is not None
        assert 'Email delivery failed' in failed_notif['message']

def test_scenario_9_invalid_login(client):
    """
    PDR Scenario 9: Invalid login
    Expected: Access is denied with an appropriate message.
    """
    # 1. Wrong user password
    res1 = client.post('/login', json={"email": "alice@example.com", "password": "WrongPassword"})
    assert res1.status_code == 401
    assert "Invalid email or password" in res1.get_json()['error']

    # 2. Non-existent user
    res2 = client.post('/login', json={"email": "nobody@example.com", "password": "AnyPassword"})
    assert res2.status_code == 401

    # 3. Wrong officer credentials
    res3 = client.post('/officer/login', json={"email": "officer@bank.com", "password": "WrongOfficerPassword"})
    assert res3.status_code == 401
    assert "Invalid officer credentials" in res3.get_json()['error']

def test_scenario_10_missing_transaction_field(client):
    """
    PDR Scenario 10: Missing transaction field
    Expected: Validation message is shown and the invalid record is not created.
    """
    login_user(client)

    # Missing institution
    res1 = client.post('/transactions', json={"amount": 500.0, "institution": ""})
    assert res1.status_code == 400
    assert "required" in res1.get_json()['error'].lower()

    # Missing amount
    res2 = client.post('/transactions', json={"institution": "Campus Cafe"})
    assert res2.status_code == 400

    # Negative / zero amount
    res3 = client.post('/transactions', json={"amount": -50.0, "institution": "Campus Cafe"})
    assert res3.status_code == 400
    assert "positive" in res3.get_json()['error'].lower()

    # Verify no invalid record was created
    invalid_rows = query_all("SELECT * FROM transactions WHERE amount <= 0;")
    assert len(invalid_rows) == 0

def test_security_rules_rejection(client):
    """
    Security check: Reject any attempt to collect PIN, OTP, CVV, or passwords.
    """
    login_user(client)
    res = client.post('/transactions', json={
        "amount": 500.0,
        "institution": "ABC College",
        "simulated_outcome": "Successful",
        "upi_pin": "123456"
    })
    assert res.status_code == 400
    assert "Security Violation" in res.get_json()['error']
