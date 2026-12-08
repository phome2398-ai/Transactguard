import functools
from flask import Blueprint, request, session, redirect, url_for, render_template, jsonify, flash
from werkzeug.security import generate_password_hash, check_password_hash
from backend.database import query_one, query_all, execute

auth_bp = Blueprint('auth', __name__)

def login_required(view):
    """Decorator to require user authentication."""
    @functools.wraps(view)
    def wrapped_view(**kwargs):
        if session.get('role') != 'user' or not session.get('user_id'):
            if request.is_json or request.path.startswith('/api/'):
                return jsonify({"error": "Unauthorized. Please log in as a user."}), 401
            flash("Please log in to continue.", "warning")
            return redirect(url_for('auth.login', next=request.url))
        return view(**kwargs)
    return wrapped_view

def officer_required(view):
    """Decorator to require officer authentication."""
    @functools.wraps(view)
    def wrapped_view(**kwargs):
        if session.get('role') != 'officer' or not session.get('officer_id'):
            if request.is_json or request.path.startswith('/api/'):
                return jsonify({"error": "Unauthorized. Please log in as an officer."}), 401
            flash("Officer authentication required.", "danger")
            return redirect(url_for('auth.officer_login'))
        return view(**kwargs)
    return wrapped_view

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    """Register a new user account (PDR Section 6, 11)."""
    if request.method == 'POST':
        data = request.get_json(silent=True) or request.form
        name = data.get('name', '').strip()
        email = data.get('email', '').strip().lower()
        phone = data.get('phone', '').strip()
        password = data.get('password', '').strip()

        # Input validation
        if not name or not email or not phone or not password:
            error = "All fields (name, email, phone, password) are required."
            if request.is_json:
                return jsonify({"error": error}), 400
            flash(error, "danger")
            return render_template('register.html')

        # Check existing email
        existing = query_one("SELECT user_id FROM users WHERE email = ?;", (email,))
        if existing:
            error = "An account with this email already exists."
            if request.is_json:
                return jsonify({"error": error}), 400
            flash(error, "danger")
            return render_template('register.html')

        # Generate sequential user_id like U001, U002...
        count = query_one("SELECT COUNT(*) as c FROM users;")['c']
        user_id = f"U{1001 + count:03d}" if count >= 10 else f"U00{count + 1}"

        # Hash password securely (werkzeug.security)
        pass_hash = generate_password_hash(password)

        execute("""
            INSERT INTO users (user_id, name, email, phone, password_hash)
            VALUES (?, ?, ?, ?, ?);
        """, (user_id, name, email, phone, pass_hash))

        session.clear()
        session['user_id'] = user_id
        session['user_name'] = name
        session['role'] = 'user'

        if request.is_json:
            return jsonify({
                "message": "User registered successfully.",
                "user_id": user_id,
                "name": name,
                "email": email
            }), 201

        flash("Registration successful! Welcome to the portal.", "success")
        return redirect(url_for('user.dashboard'))

    return render_template('register.html')

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    """Authenticate a normal user (PDR Section 6, 11, 23)."""
    if request.method == 'POST':
        data = request.get_json(silent=True) or request.form
        email = data.get('email', '').strip().lower()
        password = data.get('password', '').strip()

        if not email or not password:
            error = "Email and password are required."
            if request.is_json:
                return jsonify({"error": error}), 400
            flash(error, "danger")
            return render_template('login.html')

        user = query_one("SELECT * FROM users WHERE email = ?;", (email,))
        if user is None or not check_password_hash(user['password_hash'], password):
            error = "Invalid email or password."
            if request.is_json:
                return jsonify({"error": error}), 401
            flash(error, "danger")
            return render_template('login.html')

        session.clear()
        session['user_id'] = user['user_id']
        session['user_name'] = user['name']
        session['role'] = 'user'

        if request.is_json:
            return jsonify({
                "message": "Login successful.",
                "user_id": user['user_id'],
                "name": user['name'],
                "email": user['email'],
                "role": "user"
            }), 200

        flash(f"Welcome back, {user['name']}!", "success")
        next_url = request.args.get('next') or url_for('user.dashboard')
        return redirect(next_url)

    return render_template('login.html')

@auth_bp.route('/officer/login', methods=['GET', 'POST'])
def officer_login():
    """Authenticate a responsible officer (PDR Section 6, 11)."""
    if request.method == 'POST':
        data = request.get_json(silent=True) or request.form
        email = data.get('email', '').strip().lower()
        password = data.get('password', '').strip()

        if not email or not password:
            error = "Email and password are required."
            if request.is_json:
                return jsonify({"error": error}), 400
            flash(error, "danger")
            return render_template('officer_login.html')

        officer = query_one("SELECT * FROM officers WHERE email = ?;", (email,))
        if officer is None or not check_password_hash(officer['password_hash'], password):
            error = "Invalid officer credentials."
            if request.is_json:
                return jsonify({"error": error}), 401
            flash(error, "danger")
            return render_template('officer_login.html')

        session.clear()
        session['officer_id'] = officer['officer_id']
        session['officer_name'] = officer['name']
        session['institution'] = officer['institution']
        session['role'] = 'officer'

        if request.is_json:
            return jsonify({
                "message": "Officer login successful.",
                "officer_id": officer['officer_id'],
                "name": officer['name'],
                "institution": officer['institution'],
                "role": "officer"
            }), 200

        flash(f"Officer session active: {officer['name']}", "success")
        return redirect(url_for('officer.dashboard'))

    return render_template('officer_login.html')

@auth_bp.route('/logout')
def logout():
    """Log out current user or officer."""
    session.clear()
    flash("You have been logged out.", "info")
    return redirect(url_for('auth.login'))
