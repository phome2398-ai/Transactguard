from flask import Blueprint, request, session, jsonify, render_template, redirect, url_for, flash
from backend.routes.auth_routes import login_required
from backend.database import query_one, query_all

user_bp = Blueprint('user', __name__)

def wants_json():
    return request.is_json or 'application/json' in request.headers.get('Accept', '') or request.path.startswith('/api/')

@user_bp.route('/')
def home():
    """Root redirect depending on active user/officer session."""
    role = session.get('role')
    if role == 'user':
        return redirect(url_for('user.dashboard'))
    elif role == 'officer':
        return redirect(url_for('officer.dashboard'))
    return redirect(url_for('auth.login'))

@user_bp.route('/dashboard', methods=['GET'])
@login_required
def dashboard():
    """User Dashboard (PDR Section 6, 9)."""
    user_id = session['user_id']
    user_name = session.get('user_name', 'User')

    # Metrics
    total_txns = query_one("SELECT COUNT(*) as c FROM transactions WHERE user_id = ?;", (user_id,))['c']
    total_tickets = query_one("SELECT COUNT(*) as c FROM tickets WHERE user_id = ?;", (user_id,))['c']
    active_tickets = query_one("""
        SELECT COUNT(*) as c FROM tickets
        WHERE user_id = ? AND status != 'Resolved';
    """, (user_id,))['c']
    resolved_tickets = query_one("""
        SELECT COUNT(*) as c FROM tickets
        WHERE user_id = ? AND status = 'Resolved';
    """, (user_id,))['c']
    unread_notifs = query_one("""
        SELECT COUNT(*) as c FROM notifications
        WHERE user_id = ? AND read_status = 0;
    """, (user_id,))['c']

    # Recent transactions
    recent_txns = query_all("""
        SELECT t.*, tk.ticket_id, tk.status as ticket_status
        FROM transactions t
        LEFT JOIN tickets tk ON t.transaction_id = tk.transaction_id
        WHERE t.user_id = ?
        ORDER BY t.date_time DESC
        LIMIT 5;
    """, (user_id,))

    # Recent tickets
    recent_tickets = query_all("""
        SELECT tk.*, tx.amount, tx.institution, tx.status as txn_status
        FROM tickets tk
        JOIN transactions tx ON tk.transaction_id = tx.transaction_id
        WHERE tk.user_id = ?
        ORDER BY tk.created_at DESC
        LIMIT 5;
    """, (user_id,))

    stats = {
        "total_transactions": total_txns,
        "total_tickets": total_tickets,
        "active_tickets": active_tickets,
        "resolved_tickets": resolved_tickets,
        "unread_notifications": unread_notifs
    }

    if wants_json():
        return jsonify({
            "user": {"user_id": user_id, "name": user_name},
            "stats": stats,
            "recent_transactions": recent_txns,
            "recent_tickets": recent_tickets
        }), 200

    return render_template('dashboard.html', user_name=user_name, stats=stats, recent_txns=recent_txns, recent_tickets=recent_tickets)

@user_bp.route('/transaction/new', methods=['GET'])
@login_required
def transaction_page():
    """Transaction submission & simulation page (PDR Section 9, 14)."""
    return render_template('transaction_form.html')
