from flask import Blueprint, request, session, jsonify, render_template, redirect, url_for, flash
from backend.routes.auth_routes import login_required
from backend.database import query_one, query_all, execute

notification_bp = Blueprint('notifications', __name__)

def wants_json():
    return request.is_json or 'application/json' in request.headers.get('Accept', '') or request.path.startswith('/api/')

@notification_bp.route('/notifications', methods=['GET'])
@login_required
def notifications():
    """List in-app notifications for the logged-in user (PDR Section 6, 10, 11)."""
    user_id = session['user_id']
    notifs = query_all("""
        SELECT * FROM notifications
        WHERE user_id = ?
        ORDER BY sent_at DESC;
    """, (user_id,))

    unread_count = query_one("""
        SELECT COUNT(*) as c FROM notifications
        WHERE user_id = ? AND read_status = 0;
    """, (user_id,))['c']

    if wants_json():
        return jsonify({
            "notifications": notifs,
            "unread_count": unread_count
        }), 200

    return render_template('notifications.html', notifications=notifs, unread_count=unread_count)

@notification_bp.route('/notifications/<int:id>/read', methods=['POST'])
@login_required
def mark_read(id):
    """Mark a single notification as read."""
    user_id = session['user_id']
    execute("""
        UPDATE notifications
        SET read_status = 1
        WHERE notification_id = ? AND user_id = ?;
    """, (id, user_id))

    if wants_json():
        return jsonify({"message": f"Notification {id} marked as read."}), 200

    return redirect(url_for('notifications.notifications'))

@notification_bp.route('/notifications/read-all', methods=['POST'])
@login_required
def mark_all_read():
    """Mark all notifications for the user as read."""
    user_id = session['user_id']
    execute("""
        UPDATE notifications
        SET read_status = 1
        WHERE user_id = ?;
    """, (user_id,))

    if wants_json():
        return jsonify({"message": "All notifications marked as read."}), 200

    return redirect(url_for('notifications.notifications'))
