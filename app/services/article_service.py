from app.repositories.article_repository import ArticleRepository
from app.repositories.user_repository import UserRepository
from app.repositories.friend_repository import FriendRepository
from app.models.article_model import ArticleCreate, ArticleUpdate
from typing import List

class ArticleService:
    def __init__(self):
        self.article_repo = ArticleRepository()
        self.user_repo = UserRepository()
        self.friend_repo = FriendRepository()

    def create_article(self, article_data: ArticleCreate, author_id: str):
        data = article_data.dict()
        data["authorId"] = author_id
        return self.article_repo.create(data)

    def get_feed(self, user_id: str):
        """
        Calculates the feed based on:
        1. User's own articles
        2. Public articles of accepted friends (not blocked)
        """
        relations = self.friend_repo.find_friends(user_id)
        friend_ids = []
        for rel in relations:
            friend_id = str(rel["receiverId"] if str(rel["senderId"]) == user_id else rel["senderId"])
            friend_ids.append(friend_id)

        blocked_relations = self.friend_repo.find_blocked(user_id)
        blocked_ids = []
        for rel in blocked_relations:
            partner_id = str(rel["receiverId"] if str(rel["senderId"]) == user_id else rel["senderId"])
            blocked_ids.append(partner_id)

        active_friend_ids = [fid for fid in friend_ids if fid not in blocked_ids]

        author_ids = [user_id] + active_friend_ids
        articles = self.article_repo.find_all({
            "isPublic": True,
            "authorId": {"$in": author_ids}
        })
        return self._format_articles(articles)

    def get_my_articles(self, user_id: str):
        articles = self.article_repo.find_by_author(user_id)
        return self._format_articles(articles)

    def get_article(self, article_id: str, authenticated_user_id: str = None):
        article = self.article_repo.find_by_id(article_id)
        if not article:
            raise ValueError("Article not found")
        
        # Increment view count if viewed by someone else
        if authenticated_user_id and str(article["authorId"]) != authenticated_user_id:
            self.article_repo.increment_view_count(article_id)
            # Update local obj for formatting
            article["views"] = article.get("views", 0) + 1
            
        return self._format_article(article)

    def get_user_stats(self, user_id: str):
        my_articles = self.article_repo.find_by_author(user_id)
        friends = self.friend_repo.find_friends(user_id)
        
        total_articles = len(my_articles)
        total_friends = len(friends)
        total_views = sum(a.get("views", 0) for a in my_articles)
        
        return {
            "articlesCount": total_articles,
            "friendsCount": total_friends,
            "totalViews": total_views
        }

    def update_article(self, article_id: str, update_data: ArticleUpdate, user_id: str):
        article = self.article_repo.find_by_id(article_id)
        if not article:
            raise ValueError("Article not found")
        if str(article["authorId"]) != user_id:
            raise PermissionError("Not authorized to update this article")
        
        return self.article_repo.update(article_id, update_data.dict(exclude_unset=True))

    def delete_article(self, article_id: str, user_id: str):
        article = self.article_repo.find_by_id(article_id)
        if not article:
            raise ValueError("Article not found")
        if str(article["authorId"]) != user_id:
            raise PermissionError("Not authorized to delete this article")
        
        return self.article_repo.delete(article_id)

    def toggle_like(self, article_id: str, user_id: str):
        article = self.article_repo.find_by_id(article_id)
        if not article:
            raise ValueError("Article not found")
        
        likes = article.get("likes", [])
        if user_id in likes:
            likes.remove(user_id)
        else:
            likes.append(user_id)
            
        self.article_repo.update(article_id, {"likes": likes})
        updated_article = self.article_repo.find_by_id(article_id)
        return self._format_article(updated_article)

    def _format_articles(self, articles: List[dict]):
        return [self._format_article(a) for a in articles]

    def _format_article(self, article: dict):
        author = self.user_repo.find_by_id(str(article["authorId"]))
        likes = article.get("likes", [])
        return {
            "id": str(article["_id"]),
            "title": article["title"],
            "content": article["content"],
            "isPublic": article["isPublic"],
            "allowComments": article["allowComments"],
            "authorId": str(article["authorId"]),
            "commentCount": article.get("commentCount", 0),
            "views": article.get("views", 0),
            "likes": likes,
            "likeCount": len(likes),
            "coverImage": article.get("coverImage", ""),
            "createdAt": article["createdAt"].isoformat(),
            "updatedAt": article["updatedAt"].isoformat(),
            "author": {
                "id": str(author["_id"]),
                "fullName": author["fullName"],
                "username": author["username"],
                "avatar": author.get("avatar", "")
            } if author else None
        }
