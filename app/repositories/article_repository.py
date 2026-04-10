from app.database import get_db
from bson import ObjectId
from datetime import datetime
from typing import Optional, List

class ArticleRepository:
    def __init__(self):
        self.collection = get_db()['articles']

    def find_all(self, query: dict = {}):
        return list(self.collection.find(query).sort("createdAt", -1))

    def find_by_id(self, article_id: str):
        return self.collection.find_one({"_id": ObjectId(article_id)})

    def find_by_author(self, author_id: str):
        return list(self.collection.find({"authorId": author_id}).sort("createdAt", -1))

    def create(self, article_data: dict):
        article_data["createdAt"] = datetime.utcnow()
        article_data["updatedAt"] = datetime.utcnow()
        article_data["commentCount"] = 0
        article_data["views"] = 0
        result = self.collection.insert_one(article_data)
        article_data["_id"] = str(result.inserted_id)
        return article_data

    def update(self, article_id: str, update_data: dict):
        update_data["updatedAt"] = datetime.utcnow()
        self.collection.update_one(
            {"_id": ObjectId(article_id)},
            {"$set": update_data}
        )
        return self.find_by_id(article_id)

    def delete(self, article_id: str):
        return self.collection.delete_one({"_id": ObjectId(article_id)})

    def increment_comment_count(self, article_id: str, amount: int = 1):
        self.collection.update_one(
            {"_id": ObjectId(article_id)},
            {"$inc": {"commentCount": amount}}
        )

    def increment_view_count(self, article_id: str):
        self.collection.update_one(
            {"_id": ObjectId(article_id)},
            {"$inc": {"views": 1}}
        )
    def decrement_comment_count(self, article_id: str):
        self.collection.update_one(
            {"_id": ObjectId(article_id)},
            {"$inc": {"commentCount": -1}}
        )

    def delete_by_author(self, author_id: str):
        return self.collection.delete_many({"authorId": author_id})
