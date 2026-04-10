from flask import Blueprint, request, jsonify
from app.services.notification_service import NotificationService
from app.middleware.auth import token_required

notification_bp = Blueprint('notifications', __name__)
notification_service = NotificationService()

@notification_bp.route('/', methods=['GET'])
@token_required
def get_notifications():
    notifications = notification_service.get_user_notifications(request.user_id)
    unread_count = notification_service.get_unread_count(request.user_id)
    return jsonify({
        "notifications": notifications,
        "unreadCount": unread_count
    }), 200

@notification_bp.route('/mark-all-read', methods=['PUT'])
@token_required
def mark_all_read():
    notification_service.mark_all_as_read(request.user_id)
    return jsonify({"message": "All notifications marked as read"}), 200

@notification_bp.route('/<notification_id>/read', methods=['PUT'])
@token_required
def mark_read(notification_id):
    notification_service.mark_as_read(notification_id, request.user_id)
    return jsonify({"message": "Notification marked as read"}), 200
