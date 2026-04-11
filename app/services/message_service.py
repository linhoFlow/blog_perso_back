from app.repositories.message_repository import MessageRepository
from app.repositories.user_repository import UserRepository
from app.services.notification_service import NotificationService

class MessageService:
    def __init__(self):
        self.message_repo = MessageRepository()
        self.user_repo = UserRepository()
        self.notification_service = NotificationService()

    def send_message(self, sender_id: str, receiver_id: str, content: str):
        message = self.message_repo.create(sender_id, receiver_id, content)
        
        # Notify
        sender = self.user_repo.find_by_id(sender_id)
        name = sender["fullName"] if sender else "Quelqu'un"
        self.notification_service.create_notification(
            receiver_id,
            "new_message",
            f"{name} vous a envoyé un message",
            str(message["_id"]),
            sender_id
        )
        
        return self._format_message(message)

    def get_conversation(self, current_user_id: str, friend_id: str):
        self.message_repo.mark_as_read(friend_id, current_user_id)
        messages = self.message_repo.get_conversation(current_user_id, friend_id)
        return [self._format_message(m) for m in messages]

    def get_recent_conversations(self, user_id: str):
        messages = self.message_repo.get_recent_conversations(user_id)
        conversations = {}
        for m in messages:
            friend_id = m["receiverId"] if m["senderId"] == user_id else m["senderId"]
            if friend_id not in conversations:
                friend_user = self.user_repo.find_by_id(friend_id)
                if friend_user:
                    conversations[friend_id] = {
                        "friendId": friend_id,
                        "friend": self._format_user(friend_user),
                        "lastMessage": self._format_message(m),
                        "unreadCount": 0 if m["senderId"] == user_id or m.get("readStatus") else 1
                    }
                else:
                    conversations[friend_id] = None
            else:
                if conversations[friend_id] and m["senderId"] != user_id and not m.get("readStatus"):
                    conversations[friend_id]["unreadCount"] += 1

        return [c for c in conversations.values() if c is not None]

    def _format_message(self, m: dict):
        return {
            "id": str(m["_id"]),
            "senderId": m["senderId"],
            "receiverId": m["receiverId"],
            "content": m["content"],
            "readStatus": m.get("readStatus", False),
            "createdAt": m["createdAt"].isoformat() if hasattr(m["createdAt"], 'isoformat') else m["createdAt"]
        }
        
    def _format_user(self, user: dict):
        return {
            "id": str(user["_id"]),
            "fullName": user["fullName"],
            "username": user["username"],
            "avatar": user.get("avatar", ""),
        }
