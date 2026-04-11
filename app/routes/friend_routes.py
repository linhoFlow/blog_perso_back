from flask import Blueprint, request, jsonify
from app.services.friend_service import FriendService
from app.middleware.auth import token_required

friend_bp = Blueprint('friends', __name__)
friend_service = FriendService()

@friend_bp.route('/', methods=['GET'])
@token_required
def get_friends():
    friends = friend_service.get_friends(request.user_id)
    return jsonify(friends), 200

@friend_bp.route('/requests/received', methods=['GET'])
@token_required
def get_received_requests():
    requests = friend_service.get_received_requests(request.user_id)
    return jsonify(requests), 200

@friend_bp.route('/requests/sent', methods=['GET'])
@token_required
def get_sent_requests():
    requests = friend_service.get_sent_requests(request.user_id)
    return jsonify(requests), 200

@friend_bp.route('/blocked', methods=['GET'])
@token_required
def get_blocked():
    users = friend_service.get_blocked_users(request.user_id)
    return jsonify(users), 200

@friend_bp.route('/search', methods=['GET'])
@token_required
def search_users():
    query = request.args.get('query', '')
    users = friend_service.search_users(query, request.user_id)
    return jsonify(users), 200

@friend_bp.route('/requests', methods=['POST'])
@token_required
def send_request():
    try:
        data = request.get_json()
        receiver_id = data.get('receiverId')
        if not receiver_id:
            return jsonify({"error": "receiverId is required"}), 400
        request_obj = friend_service.send_request(request.user_id, receiver_id)
        return jsonify(request_obj), 201
    except ValueError as e:
        return jsonify({"error": str(e)}), 400

@friend_bp.route('/requests/<request_id>/accept', methods=['POST'])
@token_required
def accept_request(request_id):
    try:
        friend_service.accept_request(request_id, request.user_id)
        return jsonify({"message": "Request accepted"}), 200
    except (ValueError, PermissionError) as e:
        return jsonify({"error": str(e)}), 403

@friend_bp.route('/requests/<request_id>/reject', methods=['POST'])
@token_required
def reject_request(request_id):
    try:
        friend_service.reject_request(request_id, request.user_id)
        return jsonify({"message": "Request rejected"}), 200
    except (ValueError, PermissionError) as e:
        return jsonify({"error": str(e)}), 403

@friend_bp.route('/block/<target_id>', methods=['POST'])
@token_required
def block_user(target_id):
    friend_service.block_user(request.user_id, target_id)
    return jsonify({"message": "User blocked"}), 200

@friend_bp.route('/unblock/<target_id>', methods=['POST'])
@token_required
def unblock_user(target_id):
    friend_service.unblock_user(request.user_id, target_id)
    return jsonify({"message": "User unblocked"}), 200

@friend_bp.route('/<friend_id>', methods=['DELETE'])
@token_required
def remove_friend(friend_id):
    friend_service.remove_friend(request.user_id, friend_id)
    return jsonify({"message": "Friend removed"}), 200
