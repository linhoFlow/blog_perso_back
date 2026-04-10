from flask import Blueprint, request, jsonify
from app.services.article_service import ArticleService
from app.models.article_model import ArticleCreate, ArticleUpdate
from app.middleware.auth import token_required
from pydantic import ValidationError

article_bp = Blueprint('articles', __name__)
article_service = ArticleService()

@article_bp.route('/', methods=['GET'])
@token_required
def get_feed():
    articles = article_service.get_feed(request.user_id)
    return jsonify(articles), 200

@article_bp.route('/me', methods=['GET'])
@token_required
def get_my_articles():
    articles = article_service.get_my_articles(request.user_id)
    return jsonify(articles), 200

@article_bp.route('/<article_id>', methods=['GET'])
def get_article(article_id):
    try:
        article = article_service.get_article(article_id)
        return jsonify(article), 200
    except ValueError as e:
        return jsonify({"error": str(e)}), 404

@article_bp.route('/', methods=['POST'])
@token_required
def create_article():
    try:
        data = request.get_json()
        article_create = ArticleCreate(**data)
        article = article_service.create_article(article_create, request.user_id)
        return jsonify({"message": "Article created", "id": str(article["_id"])}), 201
    except ValidationError as e:
        return jsonify({"error": e.errors()}), 400

@article_bp.route('/<article_id>', methods=['PUT'])
@token_required
def update_article(article_id):
    try:
        data = request.get_json()
        article_update = ArticleUpdate(**data)
        article = article_service.update_article(article_id, article_update, request.user_id)
        return jsonify({"message": "Article updated"}), 200
    except (ValueError, PermissionError) as e:
        return jsonify({"error": str(e)}), 403

@article_bp.route('/<article_id>', methods=['DELETE'])
@token_required
def delete_article(article_id):
    try:
        article_service.delete_article(article_id, request.user_id)
        return jsonify({"message": "Article deleted"}), 200
    except (ValueError, PermissionError) as e:
        return jsonify({"error": str(e)}), 403

@article_bp.route('/<article_id>/like', methods=['POST'])
@token_required
def toggle_like(article_id):
    try:
        article = article_service.toggle_like(article_id, request.user_id)
        return jsonify(article), 200
    except ValueError as e:
        return jsonify({"error": str(e)}), 404
