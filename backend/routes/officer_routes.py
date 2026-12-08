from flask import Blueprint, request, session, jsonify, render_template, redirect, url_for, flash
from backend.routes.auth_routes import officer_required
from backend.database import query_one, query_all

officer_bp = Blueprint('officer', __name__)

def wants_json():
    return request.is_json or 'application/json' in request.headers.get('Accept', '') or request.path.startswith('/api/')

@officer_bp.route('/officer/dashboard', methods=['GET'])
@officer_required
def dashboard():
    """
    Officer Dashboard (PDR Section 6, 8, 10).
    Displays summary metrics and comprehensive complaint tickets list.
    """
    status_filter = request.args.get('status', '').strip()
    priority_filter = request.args.get('priority', '').strip()
    search = request.args.get('q', '').strip()

    # Calculate summary metrics
    total_tickets = query_one("SELECT COUNT(*) as c FROM tickets;")['c']
    new_tickets = query_one("SELECT COUNT(*) as c FROM tickets WHERE status = 'New';")['c']
    investigating_tickets = query_one("SELECT COUNT(*) as c FROM tickets WHERE status = 'Under Investigation';")['c']
    bank_action_tickets = query_one("SELECT COUNT(*) as c FROM tickets WHERE status = 'Requires Bank Action';")['c']
    resolved_tickets = query_one("SELECT COUNT(*) as c FROM tickets WHERE status = 'Resolved';")['c']

    # Query tickets with filters
    sql = """
        SELECT tk.*, tx.amount, tx.institution, tx.status as txn_status, tx.reference_code, tx.date_time,
               u.name as user_name, u.email as user_email
        FROM tickets tk
        JOIN transactions tx ON tk.transaction_id = tx.transaction_id
        JOIN users u ON tk.user_id = u.user_id
        WHERE 1=1
    """
    params = []

    if status_filter:
        sql += " AND tk.status = ?"
        params.append(status_filter)

    if priority_filter:
        sql += " AND tk.priority = ?"
        params.append(priority_filter)

    if search:
        sql += " AND (tk.ticket_id LIKE ? OR tk.transaction_id LIKE ? OR u.name LIKE ? OR tx.institution LIKE ?)"
        term = f"%{search}%"
        params.extend([term, term, term, term])

    sql += " ORDER BY tk.created_at DESC;"

    tickets_list = query_all(sql, params)

    metrics = {
        "total": total_tickets,
        "new": new_tickets,
        "under_investigation": investigating_tickets,
        "requires_bank_action": bank_action_tickets,
        "resolved": resolved_tickets
    }

    if wants_json():
        return jsonify({
            "metrics": metrics,
            "tickets": tickets_list
        }), 200

    return render_template(
        'officer_dashboard.html',
        officer_name=session.get('officer_name'),
        institution=session.get('institution'),
        metrics=metrics,
        tickets=tickets_list,
        current_status=status_filter,
        current_priority=priority_filter,
        current_search=search
    )
