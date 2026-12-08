from flask import Blueprint, request, session, jsonify, render_template, redirect, url_for, flash
from backend.routes.auth_routes import login_required
from backend.database import query_one, query_all
from backend.services.detection_service import DetectionService

transaction_bp = Blueprint('transactions', __name__)

def wants_json():
    return request.is_json or 'application/json' in request.headers.get('Accept', '') or request.path.startswith('/api/')

@transaction_bp.route('/transactions', methods=['GET', 'POST'])
@login_required
def transactions():
    """
    GET: View user's transaction history.
    POST: Submit simulated transaction and detect potential issues (PDR Section 3, 7, 10, 14).
    """
    user_id = session['user_id']

    if request.method == 'POST':
        data = request.get_json(silent=True) or request.form

        # Security check (PDR Section 11, 18): NEVER accept or collect PIN/OTP/CVV/bank passwords
        prohibited_fields = ['pin', 'upi_pin', 'otp', 'cvv', 'card_pin', 'bank_password']
        for field in prohibited_fields:
            if field in data and str(data[field]).strip():
                err = "Security Violation: Banking credentials (PIN, OTP, CVV) must NEVER be collected."
                if wants_json():
                    return jsonify({"error": err}), 400
                flash(err, "danger")
                return redirect(url_for('user.transaction_page'))

        amount_raw = data.get('amount')
        institution = data.get('institution', '').strip()
        simulated_outcome = data.get('simulated_outcome', 'Successful').strip()
        is_incorrect_beneficiary = str(data.get('is_incorrect_beneficiary', '')).lower() in ('true', '1', 'on', 'yes')
        discrepancy_notes = data.get('discrepancy_notes', '').strip()

        # Input validation (PDR Section 10, 23)
        if not amount_raw or not institution:
            err = "Amount and Institution / Merchant are required fields."
            if wants_json():
                return jsonify({"error": err}), 400
            flash(err, "danger")
            return redirect(url_for('user.transaction_page'))

        try:
            amount = float(amount_raw)
            if amount <= 0:
                raise ValueError()
        except ValueError:
            err = "Transaction amount must be a positive number greater than 0."
            if wants_json():
                return jsonify({"error": err}), 400
            flash(err, "danger")
            return redirect(url_for('user.transaction_page'))

        valid_outcomes = [
            'Successful', 'Pending', 'Failed', 'Network Error', 
            'Technical Error', 'Incorrect Beneficiary / Discrepancy Report'
        ]
        if simulated_outcome not in valid_outcomes and not is_incorrect_beneficiary:
            err = f"Invalid simulated outcome. Must be one of: {', '.join(valid_outcomes)}"
            if wants_json():
                return jsonify({"error": err}), 400
            flash(err, "danger")
            return redirect(url_for('user.transaction_page'))

        # Process transaction & detect problem
        result = DetectionService.classify_and_process(
            user_id=user_id,
            amount=amount,
            institution=institution,
            simulated_outcome=simulated_outcome,
            is_incorrect_beneficiary=is_incorrect_beneficiary,
            discrepancy_notes=discrepancy_notes
        )

        if wants_json():
            return jsonify(result), 201

        return redirect(url_for('transactions.transaction_detail', id=result['transaction_id']))

    # GET request: list all transactions of current user
    user_txns = query_all("""
        SELECT t.*, tk.ticket_id, tk.status as ticket_status
        FROM transactions t
        LEFT JOIN tickets tk ON t.transaction_id = tk.transaction_id
        WHERE t.user_id = ?
        ORDER BY t.date_time DESC;
    """, (user_id,))

    if wants_json():
        return jsonify({"transactions": user_txns}), 200

    return render_template('transactions_list.html', transactions=user_txns)

@transaction_bp.route('/transactions/<id>', methods=['GET'])
def transaction_detail(id):
    """View details of a single transaction and its linked ticket (PDR Section 10)."""
    current_role = session.get('role')
    current_user = session.get('user_id')
    current_officer = session.get('officer_id')

    if not current_role:
        if wants_json():
            return jsonify({"error": "Unauthorized"}), 401
        flash("Please log in to view transaction details.", "warning")
        return redirect(url_for('auth.login'))

    txn = query_one("SELECT * FROM transactions WHERE transaction_id = ?;", (id,))
    if not txn:
        if wants_json():
            return jsonify({"error": "Transaction not found."}), 404
        flash("Transaction not found.", "danger")
        return redirect(url_for('user.dashboard'))

    # Access control: users can only view their own transactions; officers can view any
    if current_role == 'user' and txn['user_id'] != current_user:
        if wants_json():
            return jsonify({"error": "Forbidden: You cannot access other users' transactions."}), 403
        flash("Access denied.", "danger")
        return redirect(url_for('user.dashboard'))

    ticket = query_one("SELECT * FROM tickets WHERE transaction_id = ?;", (id,))

    if wants_json():
        return jsonify({
            "transaction": txn,
            "ticket": ticket
        }), 200

    return render_template('transaction_result.html', transaction=txn, ticket=ticket)
