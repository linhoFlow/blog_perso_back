from app.database import get_db
from bson import ObjectId
from datetime import datetime

class MessageRepository:
    def __init__(self):
        self.collection = get_db()['messages']

    def create(self, sender_id: str, receiver_id: str, content: str):
        data = {
            "senderId": sender_id,
            "receiverId": receiver_id,
            "content": content,
            "readStatus": False,
            "createdAt": datetime.utcnow()
        }
        result = self.collection.insert_one(data)
        data["_id"] = str(result.inserted_id)
        return data

    def get_conversation(self, user1: str, user2: str):
        messages = list(self.collection.find({
            "$or": [
                {"senderId": user1, "receiverId": user2},
                {"senderId": user2, "receiverId": user1}
            ]
        }).sort("createdAt", 1))
        return messages

    def mark_as_read(self, sender_id: str, receiver_id: str):
        return self.collection.update_many(
            {"senderId": sender_id, "receiverId": receiver_id, "readStatus": False},
            {"$set": {"readStatus": True}}
        )

    def get_recent_conversations(self, user_id: str):
        messages = list(self.collection.find({
            "$or": [
                {"senderId": user_id},
                {"receiverId": user_id}
            ]
        }).sort("createdAt", -1))
        return messages

    def delete_all_for_user(self, user_id: str):
        return self.collection.delete_many({
            "$or": [
                {"senderId": user_id},
                {"receiverId": user_id}
            ]
        })
