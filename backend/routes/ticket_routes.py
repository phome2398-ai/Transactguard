from datetime import datetime
from flask import Blueprint, request, session, jsonify, render_template, redirect, url_for, flash
from backend.routes.auth_routes import login_required, officer_required
from backend.database import query_one, query_all, execute

ticket_bp = Blueprint('tickets', __name__)

def wants_json():
    return request.is_json or 'application/json' in request.headers.get('Accept', '') or request.path.startswith('/api/')

@ticket_bp.route('/tickets', methods=['GET'])
def tickets():
    """
    List support tickets (PDR Section 6, 10, 13).
    - If user: returns their submitted tickets.
    - If officer: returns all tickets.
    """
    role = session.get('role')
    user_id = session.get('user_id')
    officer_id = session.get('officer_id')

    if not role:
        if wants_json():
            return jsonify({"error": "Unauthorized"}), 401
        flash("Please log in to view tickets.", "warning")
        return redirect(url_for('auth.login'))

    if role == 'user':
        user_tickets = query_all("""
            SELECT tk.*, tx.amount, tx.institution, tx.status as txn_status, tx.reference_code
            FROM tickets tk
            JOIN transactions tx ON tk.transaction_id = tx.transaction_id
            WHERE tk.user_id = ?
            ORDER BY tk.created_at DESC;
        """, (user_id,))
        if wants_json():
            return jsonify({"tickets": user_tickets}), 200
        return render_template('tickets.html', tickets=user_tickets)

    # If officer
    all_tickets = query_all("""
        SELECT tk.*, tx.amount, tx.institution, tx.status as txn_status, tx.reference_code, u.name as user_name
        FROM tickets tk
        JOIN transactions tx ON tk.transaction_id = tx.transaction_id
        JOIN users u ON tk.user_id = u.user_id
        ORDER BY tk.created_at DESC;
    """)
    if wants_json():
        return jsonify({"tickets": all_tickets}), 200
    return render_template('tickets.html', tickets=all_tickets)

@ticket_bp.route('/tickets/<id>', methods=['GET', 'POST'])
def ticket_detail(id):
    """
    GET: View ticket details, linked transaction, and full status history audit trail.
    POST: Update ticket status and remarks (Officer only) (PDR Section 6, 10, 15).
    """
    role = session.get('role')
    user_id = session.get('user_id')
    officer_id = session.get('officer_id')

    if not role:
        if wants_json():
            return jsonify({"error": "Unauthorized"}), 401
        flash("Please log in to view ticket details.", "warning")
        return redirect(url_for('auth.login'))

    ticket = query_one("""
        SELECT tk.*, tx.amount, tx.institution, tx.status as txn_status, tx.reference_code, tx.date_time as txn_date_time,
               u.name as user_name, u.email as user_email, u.phone as user_phone
        FROM tickets tk
        JOIN transactions tx ON tk.transaction_id = tx.transaction_id
        JOIN users u ON tk.user_id = u.user_id
        WHERE tk.ticket_id = ?;
    """, (id,))

    if not ticket:
        if wants_json():
            return jsonify({"error": "Ticket not found."}), 404
        flash("Ticket not found.", "danger")
        return redirect(url_for('user.dashboard') if role == 'user' else url_for('officer.dashboard'))

    # Access control: users can only see their own tickets
    if role == 'user' and ticket['user_id'] != user_id:
        if wants_json():
            return jsonify({"error": "Forbidden: You cannot access this ticket."}), 403
        flash("Access denied.", "danger")
        return redirect(url_for('user.dashboard'))

    # POST: Officer updates status and remarks
    if request.method == 'POST':
        if role != 'officer':
            if wants_json():
                return jsonify({"error": "Forbidden: Only responsible officers can update ticket status."}), 403
            flash("Permission denied. Only officers can update ticket status.", "danger")
            return redirect(url_for('tickets.ticket_detail', id=id))

        data = request.get_json(silent=True) or request.form
        new_status = data.get('status', '').strip()
        new_remarks = data.get('remarks', '').strip()
        priority = data.get('priority', ticket['priority']).strip()

        allowed_statuses = ['New', 'Under Investigation', 'Requires Bank Action', 'Resolved']
        if new_status not in allowed_statuses:
            err = f"Invalid status '{new_status}'. Allowed statuses: {', '.join(allowed_statuses)}"
            if wants_json():
                return jsonify({"error": err}), 400
            flash(err, "danger")
            return redirect(url_for('tickets.ticket_detail', id=id))

        old_status = ticket['status']
        now = datetime.now()
        now_str = now.strftime('%Y-%m-%d %H:%M:%S')
        officer_name = session.get('officer_name', 'Officer')

        # Update tickets table
        execute("""
            UPDATE tickets
            SET status = ?, remarks = ?, priority = ?, officer_id = ?, updated_at = ?
            WHERE ticket_id = ?;
        """, (new_status, new_remarks, priority, officer_id, now_str, id))

        # Write to status_history table (PDR Section 11, 15)
        execute("""
            INSERT INTO status_history (ticket_id, old_status, new_status, changed_by, changed_at)
            VALUES (?, ?, ?, ?, ?);
        """, (id, old_status, new_status, f"{officer_name} ({officer_id})", now_str))

        # If status changed to Resolved, notify user in-app (PDR Section 8, 19, 24)
        if new_status == 'Resolved':
            res_msg = f"Your ticket {id} has been marked as Resolved. Remarks: {new_remarks or 'Issue resolved by officer.'}"
            execute("""
                INSERT INTO notifications (user_id, ticket_id, message, channel, sent_at, read_status)
                VALUES (?, ?, ?, 'in_app', ?, 0);
            """, (ticket['user_id'], id, res_msg, now_str))

        if wants_json():
            return jsonify({
                "message": "Ticket updated successfully.",
                "ticket_id": id,
                "old_status": old_status,
                "new_status": new_status,
                "remarks": new_remarks,
                "updated_at": now_str
            }), 200

        flash(f"Ticket {id} status updated to '{new_status}'.", "success")
        return redirect(url_for('tickets.ticket_detail', id=id))

    # Fetch status history audit trail
    history = query_all("""
        SELECT * FROM status_history
        WHERE ticket_id = ?
        ORDER BY changed_at ASC;
    """, (id,))

    if wants_json():
        return jsonify({
            "ticket": ticket,
            "history": history
        }), 200

    if role == 'officer':
        return render_template('officer_ticket_detail.html', ticket=ticket, history=history)
    return render_template('ticket_user_detail.html', ticket=ticket, history=history)
