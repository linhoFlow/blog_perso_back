from app.database import get_db
from bson import ObjectId
from datetime import datetime
from typing import Optional, List

class CommentRepository:
    def __init__(self):
        self.collection = get_db()['comments']

    def find_by_article(self, article_id: str):
        return list(self.collection.find({"articleId": article_id}).sort("createdAt", -1))

    def find_by_id(self, comment_id: str):
        return self.collection.find_one({"_id": ObjectId(comment_id)})

    def create(self, comment_data: dict):
        comment_data["createdAt"] = datetime.utcnow()
        comment_data["updatedAt"] = datetime.utcnow()
        comment_data["reactions"] = []
        result = self.collection.insert_one(comment_data)
        comment_data["_id"] = str(result.inserted_id)
        return comment_data

    def update(self, comment_id: str, update_data: dict):
        update_data["updatedAt"] = datetime.utcnow()
        self.collection.update_one(
            {"_id": ObjectId(comment_id)},
            {"$set": update_data}
        )
        return self.find_by_id(comment_id)

    def delete(self, comment_id: str):
        return self.collection.delete_one({"_id": ObjectId(comment_id)})

    def add_reaction(self, comment_id: str, user_id: str, reaction_type: str):
        # Remove existing reaction from this user if any
        self.collection.update_one(
            {"_id": ObjectId(comment_id)},
            {"$pull": {"reactions": {"userId": user_id}}}
        )
        # Add new reaction
        self.collection.update_one(
            {"_id": ObjectId(comment_id)},
            {"$push": {"reactions": {"userId": user_id, "type": reaction_type}}}
        )
        return self.find_by_id(comment_id)

    def remove_reaction(self, comment_id: str, user_id: str):
        self.collection.update_one(
            {"_id": ObjectId(comment_id)},
            {"$pull": {"reactions": {"userId": user_id}}}
        )
        return self.find_by_id(comment_id)

    def delete_by_user(self, user_id: str):
        return self.collection.delete_many({"authorId": user_id})
