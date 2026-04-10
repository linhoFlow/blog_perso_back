from flask import Blueprint, request, jsonify
from app.services.message_service import MessageService
from app.middleware.auth import token_required

message_bp = Blueprint('messages', __name__)
message_service = MessageService()

@message_bp.route('/', methods=['GET'])
@token_required
def get_conversations():
    conversations = message_service.get_recent_conversations(request.user_id)
    return jsonify(conversations), 200

@message_bp.route('/<friend_id>', methods=['GET'])
@token_required
def get_conversation(friend_id):
    messages = message_service.get_conversation(request.user_id, friend_id)
    return jsonify(messages), 200

@message_bp.route('/', methods=['POST'])
@token_required
def send_message():
    data = request.get_json()
    receiver_id = data.get('receiverId')
    content = data.get('content')
    if not receiver_id or not content:
        return jsonify({"error": "receiverId and content are required"}), 400
    
    message = message_service.send_message(request.user_id, receiver_id, content)
    return jsonify(message), 201
