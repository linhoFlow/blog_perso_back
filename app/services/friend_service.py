from app.repositories.friend_repository import FriendRepository
from app.repositories.user_repository import UserRepository
from app.services.notification_service import NotificationService

class FriendService:
    def __init__(self):
        self.friend_repo = FriendRepository()
        self.user_repo = UserRepository()
        self.notification_service = NotificationService()

    def get_friends(self, user_id: str):
        relations = self.friend_repo.find_friends(user_id)
        result = []
        for rel in relations:
            friend_id = rel["receiverId"] if str(rel["senderId"]) == user_id else rel["senderId"]
            friend = self.user_repo.find_by_id(friend_id)
            if friend:
                result.append({
                    "user": self._format_user(friend),
                    "status": "accepted",
                    "isBlocked": rel.get("isBlocked", False),
                    "blockedBy": str(rel.get("blockedBy")) if rel.get("blockedBy") else None,
                    "since": rel["createdAt"].isoformat()
                })
        return result

    def get_received_requests(self, user_id: str):
        requests = self.friend_repo.find_received_requests(user_id)
        return [self._format_request(r) for r in requests]

    def get_sent_requests(self, user_id: str):
        requests = self.friend_repo.find_sent_requests(user_id)
        return [self._format_request(r) for r in requests]

    def get_blocked_users(self, user_id: str):
        blocked = self.friend_repo.find_blocked(user_id)
        result = []
        for b in blocked:
            target_id = b["receiverId"] if str(b["senderId"]) == user_id else b["senderId"]
            user = self.user_repo.find_by_id(target_id)
            if user:
                result.append(self._format_user(user))
        return result

    def search_users(self, query: str, current_user_id: str):
        if not query:
            return []
            
        from app.database import get_db
        import bson
        users = list(get_db()['users'].find({
            "$and": [
                {"_id": {"$ne": bson.ObjectId(current_user_id)}},
                {"$or": [
                    {"username": {"$regex": query, "$options": "i"}},
                    {"fullName": {"$regex": query, "$options": "i"}}
                ]}
            ]
        }))
        
        results = []
        for u in users:
            uid = str(u["_id"])
            relation = self.friend_repo.find_between(current_user_id, uid)
            status = "none"
            if relation:
                # Check for block first
                if relation.get("isBlocked"):
                    if str(relation.get("blockedBy")) == current_user_id:
                        status = "blocked" # User blocked the target
                    else:
                        status = "none" # User is blocked by target (hide relationship?)
                
                if status != "blocked":
                    if relation["status"] == "accepted":
                        status = "friends"
                    elif relation["status"] == "pending":
                        if str(relation["senderId"]) == current_user_id:
                            status = "sent_pending"
                        else:
                            status = "received_pending"
                    elif relation["status"] == "rejected":
                        status = "none"
            
            u_formatted = self._format_user(u)
            u_formatted["friendshipStatus"] = status
            results.append(u_formatted)
            
        return results

    def send_request(self, sender_id: str, receiver_id: str):
        existing = self.friend_repo.find_between(sender_id, receiver_id)
        if existing:
            if existing["status"] == "rejected":
                # Supprimer l'ancienne demande refusée pour permettre une nouvelle tentative
                self.friend_repo.delete(str(existing["_id"]))
            else:
                raise ValueError("A relationship already exists")
        
        data = {"senderId": sender_id, "receiverId": receiver_id}
        request = self.friend_repo.create(data)
        
        # Notify receiver
        sender = self.user_repo.find_by_id(sender_id)
        name = sender["fullName"] if sender else "Quelqu'un"
        self.notification_service.create_notification(
            receiver_id,
            "friend_request",
            f"{name} vous a envoyé une demande d'ami",
            str(request["_id"]),
            sender_id
        )
        
        return self._format_request(request)

    def accept_request(self, request_id: str, user_id: str):
        req = self.friend_repo.find_by_id(request_id)
        if not req or str(req["receiverId"]) != user_id:
            raise PermissionError("Not authorized")
        
        updated = self.friend_repo.update_status(request_id, "accepted")
        
        # Notify sender
        receiver = self.user_repo.find_by_id(user_id)
        name = receiver["fullName"] if receiver else "Quelqu'un"
        self.notification_service.create_notification(
            str(req["senderId"]),
            "friend_accepted",
            f"{name} a accepté votre demande d'ami",
            str(req["_id"]),
            user_id
        )
        
        return updated

    def reject_request(self, request_id: str, user_id: str):
        req = self.friend_repo.find_by_id(request_id)
        if not req or str(req["receiverId"]) != user_id:
            raise PermissionError("Not authorized")
        return self.friend_repo.update_status(request_id, "rejected")

    def block_user(self, user_id: str, target_id: str):
        existing = self.friend_repo.find_between(user_id, target_id)
        if existing:
            self.friend_repo.update_block_status(str(existing["_id"]), True, user_id)
        else:
            self.friend_repo.create({
                "senderId": user_id, 
                "receiverId": target_id, 
                "status": "none", 
                "isBlocked": True, 
                "blockedBy": user_id
            })

    def unblock_user(self, user_id: str, target_id: str):
        existing = self.friend_repo.find_between(user_id, target_id)
        if existing and existing.get("isBlocked"):
            if existing.get("status") == "none":
                # If they weren't friends, just delete the record
                self.friend_repo.delete(str(existing["_id"]))
            else:
                # Keep the friendship, just unblock
                self.friend_repo.update_block_status(str(existing["_id"]), False, None)

    def remove_friend(self, user_id: str, friend_id: str):
        existing = self.friend_repo.find_between(user_id, friend_id)
        if existing:
            self.friend_repo.delete(str(existing["_id"]))

    def _format_request(self, req: dict):
        sender = self.user_repo.find_by_id(str(req["senderId"]))
        receiver = self.user_repo.find_by_id(str(req["receiverId"]))
        return {
            "id": str(req["_id"]),
            "senderId": str(req["senderId"]),
            "receiverId": str(req["receiverId"]),
            "sender": self._format_user(sender) if sender else None,
            "receiver": self._format_user(receiver) if receiver else None,
            "status": req["status"],
            "createdAt": req["createdAt"].isoformat() if hasattr(req["createdAt"], 'isoformat') else req["createdAt"]
        }

    def _format_user(self, user: dict):
        return {
            "id": str(user["_id"]),
            "fullName": user["fullName"],
            "username": user["username"],
            "email": user["email"],
            "avatar": user.get("avatar", ""),
            "createdAt": user["createdAt"].isoformat() if hasattr(user["createdAt"], 'isoformat') else user["createdAt"]
        }
