"""API routes for the messenger app."""

import json
from typing import Dict, Any, Tuple
from datetime import datetime

from .services import (
    UserService,
    MessengerService,
    DocumentService,
    TaskService,
    CalendarService,
    SheetService,
    SlideService,
    BaseService,
    EmailService,
    MeetingService,
)


def parse_json_body(body: str) -> Dict[str, Any]:
    """Parse JSON body from request."""
    try:
        return json.loads(body)
    except json.JSONDecodeError:
        return {}


class APIHandler:
    """API request handler."""

    # User endpoints
    @staticmethod
    def create_user(data: Dict[str, Any]) -> Tuple[Dict, int]:
        """POST /api/users - Create a new user."""
        try:
            name = data.get("name", "").strip()
            email = data.get("email", "").strip()
            avatar = data.get("avatar")

            if not name or not email:
                return {"error": "Name and email are required"}, 400

            user = UserService.create_user(name, email, avatar)
            return {"user": user.to_dict()}, 201
        except Exception as e:
            return {"error": str(e)}, 500

    @staticmethod
    def get_user(user_id: str) -> Tuple[Dict, int]:
        """GET /api/users/<user_id> - Get user by ID."""
        user = UserService.get_user(user_id)
        if not user:
            return {"error": "User not found"}, 404
        return {"user": user.to_dict()}, 200

    @staticmethod
    def list_users() -> Tuple[Dict, int]:
        """GET /api/users - List all users."""
        users = UserService.list_users()
        return {"users": [u.to_dict() for u in users]}, 200

    # Messenger endpoints
    @staticmethod
    def create_conversation(data: Dict[str, Any]) -> Tuple[Dict, int]:
        """POST /api/conversations - Create a new conversation."""
        try:
            name = data.get("name", "").strip()
            participants = data.get("participants", [])
            is_group = data.get("is_group", False)
            created_by = data.get("created_by")

            if not name or not participants:
                return {"error": "Name and participants are required"}, 400

            conv = MessengerService.create_conversation(
                name, participants, is_group, created_by
            )
            return {"conversation": conv.to_dict()}, 201
        except Exception as e:
            return {"error": str(e)}, 500

    @staticmethod
    def get_conversation(conv_id: str) -> Tuple[Dict, int]:
        """GET /api/conversations/<conv_id> - Get conversation."""
        conv = MessengerService.get_conversation(conv_id)
        if not conv:
            return {"error": "Conversation not found"}, 404
        return {"conversation": conv.to_dict()}, 200

    @staticmethod
    def send_message(conv_id: str, data: Dict[str, Any]) -> Tuple[Dict, int]:
        """POST /api/conversations/<conv_id>/messages - Send message."""
        try:
            sender_id = data.get("sender_id", "").strip()
            content = data.get("content", "").strip()
            message_type = data.get("message_type", "text")
            attachments = data.get("attachments", [])

            if not sender_id or not content:
                return {"error": "Sender ID and content are required"}, 400

            msg = MessengerService.send_message(
                conv_id, sender_id, content, message_type, attachments
            )
            return {"message": msg.to_dict()}, 201
        except Exception as e:
            return {"error": str(e)}, 500

    @staticmethod
    def get_messages(conv_id: str, limit: int = 50) -> Tuple[Dict, int]:
        """GET /api/conversations/<conv_id>/messages - Get messages."""
        messages = MessengerService.get_messages(conv_id, limit)
        return {"messages": [m.to_dict() for m in messages]}, 200

    # Document endpoints
    @staticmethod
    def create_document(data: Dict[str, Any]) -> Tuple[Dict, int]:
        """POST /api/documents - Create a new document."""
        try:
            title = data.get("title", "").strip()
            owner_id = data.get("owner_id", "").strip()
            content = data.get("content", "")
            format = data.get("format", "markdown")

            if not title or not owner_id:
                return {"error": "Title and owner_id are required"}, 400

            doc = DocumentService.create_document(title, owner_id, content, format)
            return {"document": doc.to_dict()}, 201
        except Exception as e:
            return {"error": str(e)}, 500

    @staticmethod
    def get_document(doc_id: str) -> Tuple[Dict, int]:
        """GET /api/documents/<doc_id> - Get document."""
        doc = DocumentService.get_document(doc_id)
        if not doc:
            return {"error": "Document not found"}, 404
        return {"document": doc.to_dict()}, 200

    @staticmethod
    def update_document(doc_id: str, data: Dict[str, Any]) -> Tuple[Dict, int]:
        """PUT /api/documents/<doc_id> - Update document."""
        try:
            content = data.get("content", "")
            if DocumentService.update_document(doc_id, content):
                return {"message": "Document updated"}, 200
            return {"error": "Document not found"}, 404
        except Exception as e:
            return {"error": str(e)}, 500

    # Task endpoints
    @staticmethod
    def create_task(data: Dict[str, Any]) -> Tuple[Dict, int]:
        """POST /api/tasks - Create a new task."""
        try:
            title = data.get("title", "").strip()
            creator_id = data.get("creator_id")
            assignee_id = data.get("assignee_id")
            description = data.get("description", "")

            if not title:
                return {"error": "Title is required"}, 400

            task = TaskService.create_task(
                title, creator_id, assignee_id, description
            )
            return {"task": task.to_dict()}, 201
        except Exception as e:
            return {"error": str(e)}, 500

    @staticmethod
    def get_user_tasks(user_id: str) -> Tuple[Dict, int]:
        """GET /api/users/<user_id>/tasks - Get tasks for user."""
        tasks = TaskService.get_tasks_for_user(user_id)
        return {"tasks": [t.to_dict() for t in tasks]}, 200

    @staticmethod
    def update_task(task_id: str, data: Dict[str, Any]) -> Tuple[Dict, int]:
        """PUT /api/tasks/<task_id> - Update task."""
        try:
            status = data.get("status")
            if status and TaskService.update_task_status(task_id, status):
                return {"message": "Task updated"}, 200
            return {"error": "Task not found"}, 404
        except Exception as e:
            return {"error": str(e)}, 500

    # Calendar endpoints
    @staticmethod
    def create_event(data: Dict[str, Any]) -> Tuple[Dict, int]:
        """POST /api/events - Create a calendar event."""
        try:
            title = data.get("title", "").strip()
            owner_id = data.get("owner_id", "").strip()
            start_time_str = data.get("start_time")
            end_time_str = data.get("end_time")
            event_type = data.get("event_type", "meeting")
            location = data.get("location", "")

            if not all([title, owner_id, start_time_str, end_time_str]):
                return {"error": "Required fields missing"}, 400

            start_time = datetime.fromisoformat(str(start_time_str))
            end_time = datetime.fromisoformat(str(end_time_str))

            event = CalendarService.create_event(
                title, owner_id, start_time, end_time, event_type, location
            )
            return {"event": event.to_dict()}, 201
        except Exception as e:
            return {"error": str(e)}, 500

    @staticmethod
    def get_user_events(user_id: str) -> Tuple[Dict, int]:
        """GET /api/users/<user_id>/events - Get events for user."""
        events = CalendarService.get_events_for_user(user_id)
        return {"events": [e.to_dict() for e in events]}, 200

    # Sheet endpoints
    @staticmethod
    def create_sheet(data: Dict[str, Any]) -> Tuple[Dict, int]:
        """POST /api/sheets - Create a new sheet."""
        try:
            title = data.get("title", "").strip()
            owner_id = data.get("owner_id", "").strip()

            if not title or not owner_id:
                return {"error": "Title and owner_id are required"}, 400

            sheet = SheetService.create_sheet(title, owner_id)
            return {"sheet": sheet.to_dict()}, 201
        except Exception as e:
            return {"error": str(e)}, 500

    @staticmethod
    def get_sheet(sheet_id: str) -> Tuple[Dict, int]:
        """GET /api/sheets/<sheet_id> - Get sheet."""
        sheet = SheetService.get_sheet(sheet_id)
        if not sheet:
            return {"error": "Sheet not found"}, 404
        return {"sheet": sheet.to_dict()}, 200

    # Slide endpoints
    @staticmethod
    def create_presentation(data: Dict[str, Any]) -> Tuple[Dict, int]:
        """POST /api/slides - Create a presentation."""
        try:
            title = data.get("title", "").strip()
            owner_id = data.get("owner_id", "").strip()

            if not title or not owner_id:
                return {"error": "Title and owner_id are required"}, 400

            slide = SlideService.create_presentation(title, owner_id)
            return {"presentation": slide.to_dict()}, 201
        except Exception as e:
            return {"error": str(e)}, 500

    @staticmethod
    def get_presentation(slide_id: str) -> Tuple[Dict, int]:
        """GET /api/slides/<slide_id> - Get presentation."""
        slide = SlideService.get_presentation(slide_id)
        if not slide:
            return {"error": "Presentation not found"}, 404
        return {"presentation": slide.to_dict()}, 200

    # Base endpoints
    @staticmethod
    def create_base(data: Dict[str, Any]) -> Tuple[Dict, int]:
        """POST /api/bases - Create a base."""
        try:
            name = data.get("name", "").strip()
            owner_id = data.get("owner_id", "").strip()

            if not name or not owner_id:
                return {"error": "Name and owner_id are required"}, 400

            base = BaseService.create_base(name, owner_id)
            return {"base": base.to_dict()}, 201
        except Exception as e:
            return {"error": str(e)}, 500

    @staticmethod
    def get_base(base_id: str) -> Tuple[Dict, int]:
        """GET /api/bases/<base_id> - Get base."""
        base = BaseService.get_base(base_id)
        if not base:
            return {"error": "Base not found"}, 404
        return {"base": base.to_dict()}, 200

    # Email endpoints
    @staticmethod
    def send_email(data: Dict[str, Any]) -> Tuple[Dict, int]:
        """POST /api/emails - Send email."""
        try:
            sender_id = data.get("sender_id", "").strip()
            recipients = data.get("recipients", [])
            subject = data.get("subject", "").strip()
            body = data.get("body", "")
            cc = data.get("cc", [])
            bcc = data.get("bcc", [])

            if not all([sender_id, recipients, subject]):
                return {"error": "sender_id, recipients, and subject are required"}, 400

            email = EmailService.send_email(sender_id, recipients, subject, body, cc, bcc)
            return {"email": email.to_dict()}, 201
        except Exception as e:
            return {"error": str(e)}, 500

    # Meeting endpoints
    @staticmethod
    def create_meeting(data: Dict[str, Any]) -> Tuple[Dict, int]:
        """POST /api/meetings - Create a meeting."""
        try:
            title = data.get("title", "").strip()
            owner_id = data.get("owner_id", "").strip()
            start_time_str = data.get("start_time")
            end_time_str = data.get("end_time")
            participants = data.get("participants", [])
            description = data.get("description", "")

            if not all([title, owner_id, start_time_str, end_time_str]):
                return {"error": "Required fields missing"}, 400

            start_time = datetime.fromisoformat(str(start_time_str))
            end_time = datetime.fromisoformat(str(end_time_str))

            meeting = MeetingService.create_meeting(
                title, owner_id, start_time, end_time, participants, description
            )
            return {"meeting": meeting.to_dict()}, 201
        except Exception as e:
            return {"error": str(e)}, 500

    @staticmethod
    def get_meeting(meeting_id: str) -> Tuple[Dict, int]:
        """GET /api/meetings/<meeting_id> - Get meeting."""
        meeting = MeetingService.get_meeting(meeting_id)
        if not meeting:
            return {"error": "Meeting not found"}, 404
        return {"meeting": meeting.to_dict()}, 200
