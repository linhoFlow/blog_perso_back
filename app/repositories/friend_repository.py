from app.database import get_db
from bson import ObjectId
from datetime import datetime

class FriendRepository:
    def __init__(self):
        self.collection = get_db()['friend_requests']

    def find_friends(self, user_id: str):
        return list(self.collection.find({
            "$or": [
                {"senderId": user_id, "status": "accepted"},
                {"receiverId": user_id, "status": "accepted"}
            ]
        }))

    def find_received_requests(self, user_id: str):
        return list(self.collection.find({"receiverId": user_id, "status": "pending"}))

    def find_sent_requests(self, user_id: str):
        return list(self.collection.find({"senderId": user_id, "status": "pending"}))

    def find_by_id(self, request_id: str):
        return self.collection.find_one({"_id": ObjectId(request_id)})

    def create(self, data: dict):
        data["createdAt"] = datetime.utcnow()
        data["status"] = data.get("status", "pending")
        data["isBlocked"] = data.get("isBlocked", False)
        data["blockedBy"] = data.get("blockedBy", None)
        result = self.collection.insert_one(data)
        data["_id"] = str(result.inserted_id)
        return data

    def update_status(self, request_id: str, status: str):
        self.collection.update_one(
            {"_id": ObjectId(request_id)},
            {"$set": {"status": status}}
        )
        return self.find_by_id(request_id)

    def update_block_status(self, request_id: str, is_blocked: bool, blocked_by: str = None):
        self.collection.update_one(
            {"_id": ObjectId(request_id)},
            {"$set": {
                "isBlocked": is_blocked,
                "blockedBy": blocked_by
            }}
        )
        return self.find_by_id(request_id)

    def delete_by_user(self, user_id: str):
        return self.collection.delete_many({"authorId": user_id})

    def delete(self, request_id: str):
        return self.collection.delete_one({"_id": ObjectId(request_id)})

    def find_between(self, user1: str, user2: str):
        return self.collection.find_one({
            "$or": [
                {"senderId": user1, "receiverId": user2},
                {"senderId": user2, "receiverId": user1}
            ]
        })

    def find_blocked(self, user_id: str):
        return list(self.collection.find({
            "isBlocked": True,
            "blockedBy": user_id
        }))

    def delete_all_for_user(self, user_id: str):
        return self.collection.delete_many({
            "$or": [
                {"senderId": user_id},
                {"receiverId": user_id}
            ]
        })
