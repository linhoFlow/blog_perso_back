from app.repositories.notification_repository import NotificationRepository
from app.repositories.user_repository import UserRepository

class NotificationService:
    def __init__(self):
        self.notification_repo = NotificationRepository()
        self.user_repo = UserRepository()

    def get_user_notifications(self, user_id: str):
        notifications = self.notification_repo.find_by_user(user_id)
        return [self._format_notification(n) for n in notifications]

    def get_unread_count(self, user_id: str):
        return self.notification_repo.count_unread(user_id)

    def create_notification(self, user_id: str, type: str, content: str, related_id: str = None, sender_id: str = None):
        data = {
            "userId": user_id,
            "type": type,
            "content": content,
            "relatedId": related_id,
            "senderId": sender_id
        }
        return self.notification_repo.create(data)

    def mark_as_read(self, notification_id: str, user_id: str):
        self.notification_repo.mark_as_read(notification_id, user_id)

    def mark_all_as_read(self, user_id: str):
        self.notification_repo.mark_all_as_read(user_id)

    def _format_notification(self, notif: dict):
        res = {
            "id": str(notif["_id"]),
            "userId": notif["userId"],
            "type": notif["type"],
            "content": notif["content"],
            "relatedId": notif.get("relatedId"),
            "senderId": notif.get("senderId"),
            "isRead": notif["isRead"],
            "createdAt": notif["createdAt"].isoformat()
        }
        
        # Add sender avatar if available
        if res.get("senderId"):
            sender = self.user_repo.find_by_id(res["senderId"])
            if sender:
                res["senderAvatar"] = sender.get("avatar", "")
                
        return res
