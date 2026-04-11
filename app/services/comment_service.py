from app.repositories.comment_repository import CommentRepository
from app.repositories.article_repository import ArticleRepository
from app.repositories.user_repository import UserRepository
from app.services.notification_service import NotificationService
from app.models.comment_model import CommentCreate, CommentUpdate
from typing import List

class CommentService:
    def __init__(self):
        self.comment_repo = CommentRepository()
        self.article_repo = ArticleRepository()
        self.user_repo = UserRepository()
        self.notification_service = NotificationService()

    def add_comment(self, comment_data: CommentCreate, user_id: str):
        article = self.article_repo.find_by_id(comment_data.articleId)
        if not article:
            raise ValueError("Article not found")
        
        data = comment_data.dict()
        data["authorId"] = user_id
        
        # Increment comment count in article
        self.article_repo.increment_comment_count(comment_data.articleId)
        
        comment = self.comment_repo.create(data)
        
        # Create notification for article author
        if str(article["authorId"]) != user_id:
            user = self.user_repo.find_by_id(user_id)
            name = user["fullName"] if user else "Quelqu'un"
            self.notification_service.create_notification(
                str(article["authorId"]),
                "comment",
                f"{name} a commenté votre article '{article['title']}'",
                str(article["_id"]),
                user_id
            )
            
        return self._format_comment(comment)

    def get_article_comments(self, article_id: str):
        comments = self.comment_repo.find_by_article(article_id)
        return [self._format_comment(c) for c in comments]

    def update_comment(self, comment_id: str, update_data: CommentUpdate, user_id: str):
        comment = self.comment_repo.find_by_id(comment_id)
        if not comment:
            raise ValueError("Comment not found")
        if str(comment["authorId"]) != user_id:
            raise PermissionError("Not authorized")
        
        updated = self.comment_repo.update(comment_id, update_data.dict())
        return self._format_comment(updated)

    def delete_comment(self, comment_id: str, user_id: str):
        comment = self.comment_repo.find_by_id(comment_id)
        if not comment:
            raise ValueError("Comment not found")
        
        article = self.article_repo.find_by_id(str(comment["articleId"]))
        
        # Permission: author of comment OR author of article
        is_author = str(comment["authorId"]) == user_id
        is_article_author = article and str(article["authorId"]) == user_id
        
        if not (is_author or is_article_author):
            raise PermissionError("Not authorized to delete this comment")
        
        # Decrement count
        self.article_repo.increment_comment_count(str(comment["articleId"]), -1)
        
        return self.comment_repo.delete(comment_id)

    def react_to_comment(self, comment_id: str, user_id: str, reaction_type: str):
        updated = self.comment_repo.add_reaction(comment_id, user_id, reaction_type)
        
        # Create notification for comment author
        if str(updated["authorId"]) != user_id:
            user = self.user_repo.find_by_id(user_id)
            name = user["fullName"] if user else "Quelqu'un"
            action = "aimé" if reaction_type == "like" else "réagi à"
            self.notification_service.create_notification(
                str(updated["authorId"]),
                "reaction",
                f"{name} a {action} votre commentaire",
                str(updated["articleId"]),
                user_id
            )
            
        return self._format_comment(updated)

    def _format_comment(self, comment: dict):
        author = self.user_repo.find_by_id(str(comment["authorId"]))
        return {
            "id": str(comment["_id"]),
            "articleId": str(comment["articleId"]),
            "authorId": str(comment["authorId"]),
            "parentId": str(comment["parentId"]) if comment.get("parentId") else None,
            "content": comment["content"],
            "reactions": comment.get("reactions", []),
            "createdAt": comment["createdAt"].isoformat(),
            "updatedAt": comment["updatedAt"].isoformat(),
            "author": {
                "id": str(author["_id"]),
                "fullName": author["fullName"],
                "username": author["username"],
                "avatar": author.get("avatar", "")
            } if author else None
        }
