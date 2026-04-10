from flask import Blueprint, request, jsonify
from app.services.comment_service import CommentService
from app.models.comment_model import CommentCreate, CommentUpdate
from app.middleware.auth import token_required
from pydantic import ValidationError

comment_bp = Blueprint('comments', __name__)
comment_service = CommentService()

@comment_bp.route('/article/<article_id>', methods=['GET'])
def get_article_comments(article_id):
    comments = comment_service.get_article_comments(article_id)
    return jsonify(comments), 200

@comment_bp.route('/', methods=['POST'])
@token_required
def add_comment():
    try:
        data = request.get_json()
        comment_create = CommentCreate(**data)
        comment = comment_service.add_comment(comment_create, request.user_id)
        return jsonify(comment), 201
    except ValidationError as e:
        return jsonify({"error": e.errors()}), 400
    except ValueError as e:
        return jsonify({"error": str(e)}), 404

@comment_bp.route('/<comment_id>', methods=['PUT'])
@token_required
def update_comment(comment_id):
    try:
        data = request.get_json()
        comment_update = CommentUpdate(**data)
        comment = comment_service.update_comment(comment_id, comment_update, request.user_id)
        return jsonify(comment), 200
    except (ValueError, PermissionError) as e:
        return jsonify({"error": str(e)}), 403

@comment_bp.route('/<comment_id>', methods=['DELETE'])
@token_required
def delete_comment(comment_id):
    try:
        comment_service.delete_comment(comment_id, request.user_id)
        return jsonify({"message": "Comment deleted"}), 200
    except (ValueError, PermissionError) as e:
        return jsonify({"error": str(e)}), 403

@comment_bp.route('/<comment_id>/react', methods=['POST'])
@token_required
def react_to_comment(comment_id):
    data = request.get_json()
    reaction_type = data.get('type')
    if not reaction_type:
        return jsonify({"error": "Reaction type required"}), 400
    
    comment = comment_service.react_to_comment(comment_id, request.user_id, reaction_type)
    return jsonify(comment), 200
