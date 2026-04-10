from flask import Blueprint, request, jsonify
from app.services.auth_service import AuthService
from app.services.article_service import ArticleService
from app.models.user_model import UserCreate, UserUpdate
from app.middleware.auth import token_required
from pydantic import ValidationError

auth_bp = Blueprint('auth', __name__)
auth_service = AuthService()
article_service = ArticleService()

@auth_bp.route('/register', methods=['POST'])
def register():
    try:
        data = request.get_json()
        user_create = UserCreate(**data)
        result = auth_service.register(user_create)
        return jsonify(result), 201
    except ValueError as e:
        return jsonify({"error": str(e)}), 400
    except ValidationError as e:
        return jsonify({"error": e.errors()}), 400

@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    try:
        result = auth_service.login(data.get('username'), data.get('password'))
        return jsonify(result), 200
    except ValueError as e:
        return jsonify({"error": str(e)}), 401

@auth_bp.route('/profile', methods=['GET'])
@token_required
def get_profile():
    user = auth_service.get_user_by_id(request.user_id)
    if user:
        return jsonify(user), 200
    return jsonify({"error": "User not found"}), 404

@auth_bp.route('/profile', methods=['PUT'])
@token_required
def update_profile():
    try:
        data = request.get_json()
        print(f"DEBUG: Update profile request. Data: {data}")
        user_update = UserUpdate(**data)
        user = auth_service.update_user(request.user_id, user_update)
        return jsonify(user), 200
    except Exception as e:
        print(f"DEBUG: Update profile error: {str(e)}")
        return jsonify({"error": str(e)}), 400

@auth_bp.route('/stats', methods=['GET'])
@token_required
def get_stats():
    stats = article_service.get_user_stats(request.user_id)
    return jsonify(stats), 200

@auth_bp.route('/password', methods=['PUT'])
@token_required
def change_password():
    data = request.get_json()
    try:
        auth_service.change_password(
            request.user_id, 
            data.get('oldPassword'), 
            data.get('newPassword')
        )
        return jsonify({"message": "Mot de passe modifié avec succès"}), 200
    except ValueError as e:
        return jsonify({"error": str(e)}), 400

@auth_bp.route('/account', methods=['DELETE'])
@token_required
def delete_account():
    auth_service.delete_user(request.user_id)
    return jsonify({"message": "Compte supprimé avec succès"}), 200

@auth_bp.route('/forgot-password', methods=['POST'])
def forgot_password():
    data = request.get_json()
    try:
        auth_service.forgot_password(data.get('email'))
        return jsonify({"message": "Code envoyé par email"}), 200
    except ValueError as e:
        return jsonify({"error": str(e)}), 400

@auth_bp.route('/verify-code', methods=['POST'])
def verify_code():
    data = request.get_json()
    try:
        auth_service.verify_reset_code(data.get('email'), data.get('code'))
        return jsonify({"message": "Code vérifié avec succès"}), 200
    except ValueError as e:
        return jsonify({"error": str(e)}), 400

@auth_bp.route('/reset-password', methods=['POST'])
def reset_password():
    data = request.get_json()
    try:
        auth_service.reset_password(
            data.get('email'), 
            data.get('code'), 
            data.get('newPassword')
        )
        return jsonify({"message": "Mot de passe réinitialisé avec succès"}), 200
    except ValueError as e:
        return jsonify({"error": str(e)}), 400

@auth_bp.route('/profile-image', methods=['POST'])
@token_required
def upload_profile_image():
    print(f"DEBUG: Profile image upload request. Files: {request.files}")
    if 'file' not in request.files:
        print("DEBUG: 'file' not in request.files")
        return jsonify({"error": "Aucun fichier n'a été envoyé"}), 400
    
    file = request.files['file']
    print(f"DEBUG: Received file: {file.filename}")
    try:
        avatar_url = auth_service.update_profile_image(request.user_id, file)
        return jsonify({"avatar": avatar_url}), 200
    except ValueError as e:
        return jsonify({"error": str(e)}), 400
    except Exception as e:
        return jsonify({"error": f"Erreur serveur: {str(e)}"}), 500

