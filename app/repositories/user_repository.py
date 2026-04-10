from app.database import get_db
from bson import ObjectId
from datetime import datetime
from typing import Optional

class UserRepository:
    def __init__(self):
        self.collection = get_db()['users']

    def find_by_email(self, email: str):
        return self.collection.find_one({"email": email})

    def find_by_username(self, username: str):
        return self.collection.find_one({"username": username})

    def find_by_id(self, user_id: str):
        return self.collection.find_one({"_id": ObjectId(user_id)})

    def create(self, user_data: dict):
        user_data["createdAt"] = datetime.utcnow()
        user_data["updatedAt"] = datetime.utcnow()
        result = self.collection.insert_one(user_data)
        user_data["_id"] = str(result.inserted_id)
        return user_data

    def update(self, user_id: str, update_data: dict):
        update_data["updatedAt"] = datetime.utcnow()
        self.collection.update_one(
            {"_id": ObjectId(user_id)},
            {"$set": update_data}
        )
        return self.find_by_id(user_id)
