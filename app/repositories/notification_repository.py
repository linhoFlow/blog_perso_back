from app.database import get_db
from bson import ObjectId
from datetime import datetime

class NotificationRepository:
    def __init__(self):
        self.collection = get_db()['notifications']

    def find_by_user(self, user_id: str, limit: int = 50):
        return list(self.collection.find({"userId": user_id}).sort("createdAt", -1).limit(limit))

    def count_unread(self, user_id: str):
        return self.collection.count_documents({"userId": user_id, "isRead": False})

    def create(self, data: dict):
        data["createdAt"] = datetime.utcnow()
        data["isRead"] = False
        result = self.collection.insert_one(data)
        data["_id"] = str(result.inserted_id)
        return data

    def mark_as_read(self, notification_id: str, user_id: str):
        return self.collection.update_one(
            {"_id": ObjectId(notification_id), "userId": user_id},
            {"$set": {"isRead": True}}
        )

    def mark_all_as_read(self, user_id: str):
        return self.collection.update_many(
            {"userId": user_id, "isRead": False},
            {"$set": {"isRead": True}}
        )

    def delete_old(self, user_id: str, days: int = 30):
        # Optional: cleanup old notifications
        pass

    def delete_all_for_user(self, user_id: str):
        return self.collection.delete_many({"userId": user_id})
