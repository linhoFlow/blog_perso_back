from app.repositories.user_repository import UserRepository
from app.services.email_service import EmailService
from app.utils.hash import hash_password, check_password
from app.middleware.auth import create_access_token
from app.models.user_model import UserCreate, UserUpdate
import os
import uuid
from werkzeug.utils import secure_filename
from flask import current_app
from bson import ObjectId

class AuthService:
    def __init__(self):
        self.user_repo = UserRepository()
        self.email_service = EmailService()

    def register(self, user_data: UserCreate):
        if self.user_repo.find_by_email(user_data.email):
            raise ValueError("L'adresse email est déjà utilisée")
        
        if self.user_repo.find_by_username(user_data.username):
            raise ValueError("Le nom d'utilisateur est déjà pris")
        
        user_dict = user_data.dict()
        user_dict["password"] = hash_password(user_data.password)
        
        return self.user_repo.create(user_dict)

    def login(self, identifier: str, password: str):
        """Login by email or username"""
        # Try email first
        user = self.user_repo.find_by_email(identifier)
        # Try username if email not found
        if not user:
            user = self.user_repo.find_by_username(identifier)
        
        if not user or not check_password(password, user["password"]):
            raise ValueError("Identifiants invalides")
            
        token = create_access_token({
            "sub": str(user["_id"]),
            "email": user["email"]
        })
        
        # Format user for response (removing password)
        user_resp = self.format_user(user)
        
        return {"token": token, "user": user_resp}


    def forgot_password(self, email: str):
        print(f"DEBUG: Forgot password request for email: {email}")
        user = self.user_repo.find_by_email(email)
        if not user:
            print(f"DEBUG: User not found for email: {email}")
            raise ValueError("Aucun compte n'est associé à cet email")
        
        # Generate 6-digit code
        import random
        code = str(random.randint(100000, 999999))
        print(f"DEBUG: Generated code {code} for {email}")
        
        # Save code to DB
        self.user_repo.update(str(user["_id"]), {"resetCode": code})
        
        # Send email
        print(f"DEBUG: Attempting to send email to {email}...")
        if self.email_service.send_reset_code(email, code):
            print(f"DEBUG: Email sent successfully to {email}")
            return True
        else:
            print(f"DEBUG: Failed to send email to {email}")
            raise ValueError("Erreur lors de l'envoi de l'email")

    def verify_reset_code(self, email: str, code: str):
        user = self.user_repo.find_by_email(email)
        if not user:
            raise ValueError("Utilisateur non trouvé")
        
        if user.get("resetCode") != code:
            raise ValueError("Code de vérification incorrect")
        
        return True

    def reset_password(self, email: str, code: str, new_password: str):
        user = self.user_repo.find_by_email(email)
        if not user or user.get("resetCode") != code:
            raise ValueError("Action non autorisée ou code invalide")
        
        self.user_repo.update(
            str(user["_id"]), 
            {
                "password": hash_password(new_password),
                "resetCode": None
            }
        )
        return True

    def get_user_by_id(self, user_id: str):
        user = self.user_repo.find_by_id(user_id)
        if user:
            return self.format_user(user)
        return None

    def update_user(self, user_id: str, update_data):
        # Convert Pydantic model to dict and remove None values
        data = {k: v for k, v in update_data.dict().items() if v is not None}
        updated_user = self.user_repo.update(user_id, data)
        return self.format_user(updated_user)

    def change_password(self, user_id: str, old_password: str, new_password: str):
        user = self.user_repo.find_by_id(user_id)
        if not user or not check_password(old_password, user["password"]):
            raise ValueError("Ancien mot de passe incorrect")
        
        self.user_repo.update(user_id, {"password": hash_password(new_password)})
        return True

    def delete_user(self, user_id: str):
        # Import child services/repositories locally to avoid circular dependencies if any
        from app.repositories.article_repository import ArticleRepository
        from app.repositories.comment_repository import CommentRepository
        from app.repositories.friend_repository import FriendRepository
        from app.repositories.notification_repository import NotificationRepository
        from app.repositories.message_repository import MessageRepository

        # Cleanup process
        ArticleRepository().delete_by_author(user_id)
        CommentRepository().delete_by_user(user_id)
        FriendRepository().delete_all_for_user(user_id)
        NotificationRepository().delete_all_for_user(user_id)
        MessageRepository().delete_all_for_user(user_id)
        
        # Finally delete the user
        result = self.user_repo.collection.delete_one({"_id": ObjectId(user_id)})
        return result.deleted_count > 0

    def update_profile_image(self, user_id: str, file):
        if not file:
            raise ValueError("Aucun fichier fourni")
        
        # Validate file extension
        allowed_extensions = {'png', 'jpg', 'jpeg', 'gif'}
        filename = secure_filename(file.filename)
        ext = filename.rsplit('.', 1)[1].lower() if '.' in filename else ''
        
        if ext not in allowed_extensions:
            raise ValueError("Format de fichier non support (JPG, PNG, GIF uniquement)")
        
        # Generate unique filename
        unique_filename = f"{uuid.uuid4().hex}.{ext}"
        filepath = os.path.join(current_app.config['UPLOAD_FOLDER'], unique_filename)
        
        # Save file
        file.save(filepath)
        
        # Update user avatar URL
        avatar_url = f"http://localhost:5000/uploads/{unique_filename}"
        self.user_repo.update(user_id, {"avatar": avatar_url})
        
        return avatar_url

    def format_user(self, user: dict):
        return {
            "id": str(user["_id"]),
            "email": user["email"],
            "fullName": user["fullName"],
            "username": user["username"],
            "avatar": user.get("avatar", ""),
            "bio": user.get("bio", ""),
            "notificationSettings": user.get("notificationSettings", {
                "email": True,
                "push": False,
                "newArticle": True,
                "newFriend": True
            }),
            "isPublic": user.get("isPublic", True),
            "createdAt": user["createdAt"].isoformat() if hasattr(user["createdAt"], "isoformat") else user["createdAt"]
        }
