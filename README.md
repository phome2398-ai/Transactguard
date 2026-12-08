# Transaction Problem Detection and Alert System
**5th-Semester Academic Mini Project**

A web-based digital payment issue detection, complaint/ticket generation, officer alerting, and status tracking system built strictly according to the Pre-Document Report (PDR) specifications.

---

## 🚀 Key Features (PDR Sections 3, 5, 7, 14, 15, 16)
1. **Simulation-Safe Architecture**: Simulates payment outcomes (`Successful`, `Pending`, `Failed`, `Network Error`, `Technical Error`, `Incorrect Beneficiary`) without accessing restricted real bank or UPI backend credentials.
2. **Automated Ticket Generation**: Non-successful transactions immediately receive an auto-generated support ticket (e.g. `TKT1001`), problem classification, and priority.
3. **Structured Officer Email Alerting**: Triggers structured email alerts formatted according to PDR Section 16 via SMTP. If the email server is offline or fails, the ticket is safely stored and failure is logged in notifications.
4. **End-to-End Status Lifecycle**: Officers manage tickets through the workflow: `New` &rarr; `Under Investigation` &rarr; `Requires Bank Action` &rarr; `Resolved`.
5. **Complete Audit Trail**: Every status change is timestamped and recorded in the `status_history` table with handler identity.
6. **User Tracking & Notifications**: Users monitor ticket status and remarks in real time, receiving in-app alerts upon resolution.
7. **Strict Academic Security**: Passwords hashed with `werkzeug.security`. Never collects sensitive credentials (PINs, OTPs, CVVs, bank passwords).

---

## 🛠️ Technology Stack
- **Frontend**: HTML5, CSS3, Vanilla JavaScript (No React/Vue)
- **Backend**: Python 3.13 + Flask
- **Database**: SQLite with parameterized SQL queries (migratable to MySQL / PostgreSQL)
- **Email**: SMTP via Python standard library `smtplib` + credentials in `.env`
- **Testing**: `pytest` test suite + Postman Collection

---

## 📁 Project Directory Structure
```
mini project/
├── backend/
│   ├── app.py                # Flask application factory, filters & error handlers
│   ├── config.py             # Configuration reader (.env)
│   ├── database.py           # SQLite connection manager & query helpers
│   ├── routes/
│   │   ├── auth_routes.py    # /register, /login, /officer/login, /logout
│   │   ├── user_routes.py    # /dashboard, /transaction/new
│   │   ├── transaction_routes.py # /transactions, /transactions/<id>
│   │   ├── ticket_routes.py  # /tickets, /tickets/<id>
│   │   ├── officer_routes.py # /officer/dashboard
│   │   └── notification_routes.py # /notifications, mark-read
│   └── services/
│       ├── detection_service.py # Issue detection & auto-ticket creation
│       └── email_service.py     # Structured officer email alerting
├── frontend/
│   ├── static/
│   │   ├── css/style.css     # Clean responsive design
│   │   └── js/main.js        # Vanilla JS helpers & notification badge poll
│   └── templates/            # HTML5 Jinja2 templates for all PDR pages
├── database/
│   ├── schema.sql            # Table definitions & indexes (PDR Section 11)
│   ├── seed.py               # Seed script with officer, users & sample data
│   └── transaction_alert_system.db # SQLite database
├── tests/
│   ├── conftest.py           # Pytest fixtures & isolated test DB
│   ├── test_scenarios.py     # 10 test scenarios covering PDR Section 23
│   └── Transaction_System.postman_collection.json # Postman API suite
├── docs/
│   ├── architecture.md       # High-level architecture & ER diagram
│   └── api_spec.md           # REST API specification
├── .env.example              # Template environment variables
├── requirements.txt          # Python dependencies
└── README.md                 # Complete documentation & demo guide
```

---

## ⚙️ Quick Setup & Installation

### 1. Activate Environment & Install Dependencies
Open PowerShell or Terminal in the project root:
```powershell
# Create virtual environment if needed
python -m venv venv

# Activate virtual environment
.\venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt
```

### 2. Environment Configuration
Copy `.env.example` to `.env` (already created with default local settings):
```bash
cp .env.example .env
```

### 3. Initialize & Seed Database
Run the seed script to create the schema and populate sample transactions covering every status:
```powershell
python database/seed.py
```

### 4. Run the Web Application
```powershell
python backend/app.py
```
Open your browser at: **`http://127.0.0.1:5000`**

---

## 👥 Pre-Seeded Demo Accounts

| Role | Name | Email | Password | Details |
| :--- | :--- | :--- | :--- | :--- |
| **Responsible Officer** | Officer Sharma | `officer@bank.com` | `Officer@123` | Central Bank / Campus Portal |
| **Standard User 1** | Alice Smith | `alice@example.com` | `Alice@123` | Student account with history |
| **Standard User 2** | Bob Johnson | `bob@example.com` | `Bob@123` | Student account with history |

*(The login pages include 1-click Quick Login demo buttons for instant access).*

---

## 🧪 Running Automated Tests (PDR Section 23)

Run the complete test suite covering all 10 scenarios in Section 23 of the PDR:
```powershell
python -m pytest -v tests/test_scenarios.py
```

### Test Coverage Summary:
- ✅ `test_scenario_1_successful_transaction`: Shows successful status; no complaint ticket created.
- ✅ `test_scenario_2_pending_transaction`: Shows pending issue; automatically generates ticket.
- ✅ `test_scenario_3_failed_transaction`: Creates ticket with 'Failed' category.
- ✅ `test_scenario_4_network_error`: Creates ticket with 'Network Error' category and High priority.
- ✅ `test_scenario_5_technical_error`: Creates ticket with 'Technical Error' category.
- ✅ `test_scenario_6_incorrect_beneficiary_reported`: Creates discrepancy complaint ticket for investigation.
- ✅ `test_scenario_7_officer_updates_status`: Officer updates status & remarks; writes `status_history` audit; user notified upon resolution.
- ✅ `test_scenario_8_email_failure`: Handles SMTP failure safely; ticket stored and error logged.
- ✅ `test_scenario_9_invalid_login`: Denies unauthorized access with error message.
- ✅ `test_scenario_10_missing_transaction_field`: Rejects invalid input with validation message; record not created.
- ✅ `test_security_rules_rejection`: Strictly rejects banking credentials (PIN/OTP/CVV).

---

## 🎬 Expected Final Demonstration Walkthrough (PDR Section 24)

1. **Open the Application**: Navigate to `http://127.0.0.1:5000/`.
2. **Log in as User**: Click "User Login", then click the **Alice Smith** quick-login button (`alice@example.com` / `Alice@123`).
3. **Demonstrate Successful Transaction**:
   - Click "➕ Simulate Transaction".
   - Click demo button **1. Success (₹500)** (Institution: `ABC College`, Outcome: `Successful`).
   - Click "Submit Simulated Transaction".
   - View the green success receipt showing Transaction ID (e.g. `TXN1007`) and note: *"No complaint ticket is required"*.
4. **Demonstrate Problem Detection & Automatic Ticket Generation**:
   - Click "Simulate Another".
   - Click demo button **2. Pending (₹1200)** (Institution: `ABC Exam Cell`, Outcome: `Pending`).
   - Click "Submit Simulated Transaction".
   - System immediately detects problem condition and shows warning receipt:
     * Generated unique Ticket ID (e.g. `TKT1006`).
     * Problem: `Payment Pending: Transaction has not reached a final state`.
     * Structured email alert dispatched note.
5. **View Stored Database Record & Notification**:
   - Click "Notifications" in top navigation to see the instant in-app alert with the ticket ID.
   - Click "History" in navigation to view the transaction listed with its reference code and linked ticket.
6. **Log in as Responsible Officer**:
   - Log out and click "Officer Portal" (or navigate to `/officer/login`).
   - Click the **Officer Sharma** quick-login button (`officer@bank.com` / `Officer@123`).
   - The **Officer Grievance Console** displays real-time metrics across all complaints (`Total`, `New Alerts`, `Under Investigation`, `Requires Bank Action`, `Resolved`).
7. **Investigate Ticket & Update Status**:
   - Find the newly generated ticket in the complaints queue and click **"Investigate &rarr;"**.
   - Review complainant info, amount, institution, and reference code.
   - Change Status to **"Under Investigation"**, enter remarks: *"Checking transaction switch with gateway provider"*, and click **"Save Status Update & Remarks"**.
   - Notice the status history timeline immediately appends the audit entry.
   - Next, update Status to **"Resolved"**, enter remarks: *"Reconciliation complete. Funds credited to institution account."*, and save.
8. **Verify User Tracking & Final Resolution Notification**:
   - Log out and log back in as **Alice Smith**.
   - Open "My Tickets", click "Track" on the ticket.
   - Notice the visual stepper bar is now at **Stage 3: Resolved**, the officer remarks are shown, and the complete audit trail is displayed.
   - Open "Notifications" to view the automatic resolution notification!

---

## 📬 Postman API Collection
Import `tests/Transaction_System.postman_collection.json` into Postman to test all endpoints (`/register`, `/login`, `/transactions`, `/tickets`, `/officer/dashboard`, `/notifications`) with preconfigured JSON payloads.
