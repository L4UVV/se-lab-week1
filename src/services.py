"""Business logic services for different domains."""

from typing import Dict, List, Optional, Any
from datetime import datetime
from .models import (
    User,
    Message,
    Conversation,
    Document,
    Task,
    CalendarEvent,
    Sheet,
    Slide,
    Base,
    Email,
    Meeting,
    MessageType,
    TaskStatus,
    EventType,
)
from .database import db, generate_id, get_timestamp


class UserService:
    """User management service."""

    @staticmethod
    def create_user(name: str, email: str, avatar: Optional[str] = None) -> User:
        """Create a new user."""
        user_id = generate_id()
        now = get_timestamp()
        query = """
            INSERT INTO users (id, name, email, avatar, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?)
        """
        db.execute_insert(query, (user_id, name, email, avatar, now, now))
        return User(id=user_id, name=name, email=email, avatar=avatar)

    @staticmethod
    def get_user(user_id: str) -> Optional[User]:
        """Get user by ID."""
        results = db.execute("SELECT * FROM users WHERE id = ?", (user_id,))
        if results:
            r = results[0]
            return User(
                id=r["id"],
                name=r["name"],
                email=r["email"],
                avatar=r["avatar"],
                status=r["status"],
            )
        return None

    @staticmethod
    def list_users() -> List[User]:
        """List all users."""
        results = db.execute("SELECT * FROM users ORDER BY created_at DESC")
        return [
            User(
                id=r["id"],
                name=r["name"],
                email=r["email"],
                avatar=r["avatar"],
                status=r["status"],
            )
            for r in results
        ]

    @staticmethod
    def update_user_status(user_id: str, status: str) -> bool:
        """Update user status."""
        now = get_timestamp()
        db.execute_update(
            "UPDATE users SET status = ?, updated_at = ? WHERE id = ?",
            (status, now, user_id),
        )
        return True


class MessengerService:
    """Messenger/Chat service."""

    @staticmethod
    def create_conversation(
        name: str,
        participants: List[str],
        is_group: bool = False,
        created_by: Optional[str] = None,
    ) -> Conversation:
        """Create a new conversation."""
        conv_id = generate_id()
        now = get_timestamp()
        query = """
            INSERT INTO conversations (id, name, is_group, created_by, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?)
        """
        db.execute_insert(query, (conv_id, name, is_group, created_by, now, now))

        # Add participants
        for user_id in participants:
            db.execute_insert(
                "INSERT INTO conversation_participants (conversation_id, user_id, joined_at) VALUES (?, ?, ?)",
                (conv_id, user_id, now),
            )

        return Conversation(
            id=conv_id,
            name=name,
            participants=participants,
            is_group=is_group,
            created_by=created_by,
        )

    @staticmethod
    def get_conversation(conv_id: str) -> Optional[Conversation]:
        """Get conversation by ID."""
        results = db.execute("SELECT * FROM conversations WHERE id = ?", (conv_id,))
        if not results:
            return None

        r = results[0]
        # Get participants
        participants_rows = db.execute(
            "SELECT user_id FROM conversation_participants WHERE conversation_id = ?",
            (conv_id,),
        )
        participants = [p["user_id"] for p in participants_rows]

        return Conversation(
            id=r["id"],
            name=r["name"],
            participants=participants,
            is_group=r["is_group"],
            created_by=r["created_by"],
        )

    @staticmethod
    def send_message(
        conversation_id: str,
        sender_id: str,
        content: str,
        message_type: str = "text",
        attachments: Optional[List[str]] = None,
    ) -> Message:
        """Send a message."""
        msg_id = generate_id()
        now = get_timestamp()
        query = """
            INSERT INTO messages (id, conversation_id, sender_id, content, message_type, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
        """
        db.execute_insert(
            query,
            (msg_id, conversation_id, sender_id, content, message_type, now),
        )

        return Message(
            id=msg_id,
            conversation_id=conversation_id,
            sender_id=sender_id,
            content=content,
            message_type=MessageType(message_type),
            attachments=attachments or [],
        )

    @staticmethod
    def get_messages(conversation_id: str, limit: int = 50) -> List[Message]:
        """Get messages from a conversation."""
        results = db.execute(
            """SELECT * FROM messages WHERE conversation_id = ? AND deleted = 0
               ORDER BY created_at DESC LIMIT ?""",
            (conversation_id, limit),
        )
        messages = []
        for r in results:
            messages.append(
                Message(
                    id=r["id"],
                    conversation_id=r["conversation_id"],
                    sender_id=r["sender_id"],
                    content=r["content"],
                    message_type=MessageType(r["message_type"]),
                    created_at=datetime.fromisoformat(r["created_at"]),
                )
            )
        return list(reversed(messages))

    @staticmethod
    def delete_message(message_id: str) -> bool:
        """Soft delete a message."""
        db.execute_update(
            "UPDATE messages SET deleted = 1 WHERE id = ?", (message_id,)
        )
        return True

    @staticmethod
    def edit_message(message_id: str, new_content: str) -> bool:
        """Edit a message."""
        now = get_timestamp()
        db.execute_update(
            "UPDATE messages SET content = ?, edited = 1, edited_at = ? WHERE id = ?",
            (new_content, now, message_id),
        )
        return True


class DocumentService:
    """Document management service."""

    @staticmethod
    def create_document(
        title: str, owner_id: str, content: str = "", format: str = "markdown"
    ) -> Document:
        """Create a new document."""
        doc_id = generate_id()
        now = get_timestamp()
        query = """
            INSERT INTO documents (id, title, owner_id, content, format, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """
        db.execute_insert(query, (doc_id, title, owner_id, content, format, now, now))
        return Document(id=doc_id, title=title, owner_id=owner_id, content=content)

    @staticmethod
    def get_document(doc_id: str) -> Optional[Document]:
        """Get document by ID."""
        results = db.execute("SELECT * FROM documents WHERE id = ?", (doc_id,))
        if results:
            r = results[0]
            return Document(
                id=r["id"],
                title=r["title"],
                owner_id=r["owner_id"],
                content=r["content"],
                format=r["format"],
            )
        return None

    @staticmethod
    def update_document(doc_id: str, content: str) -> bool:
        """Update document content."""
        now = get_timestamp()
        db.execute_update(
            "UPDATE documents SET content = ?, version = version + 1, updated_at = ? WHERE id = ?",
            (content, now, doc_id),
        )
        return True


class TaskService:
    """Task management service."""

    @staticmethod
    def create_task(
        title: str,
        creator_id: Optional[str] = None,
        assignee_id: Optional[str] = None,
        description: Optional[str] = None,
    ) -> Task:
        """Create a new task."""
        task_id = generate_id()
        now = get_timestamp()
        query = """
            INSERT INTO tasks (id, title, description, creator_id, assignee_id, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """
        db.execute_insert(
            query,
            (task_id, title, description, creator_id, assignee_id, now, now),
        )
        return Task(
            id=task_id,
            title=title,
            description=description,
            creator_id=creator_id,
            assignee_id=assignee_id,
        )

    @staticmethod
    def update_task_status(task_id: str, status: str) -> bool:
        """Update task status."""
        now = get_timestamp()
        db.execute_update(
            "UPDATE tasks SET status = ?, updated_at = ? WHERE id = ?",
            (status, now, task_id),
        )
        return True

    @staticmethod
    def get_tasks_for_user(user_id: str) -> List[Task]:
        """Get tasks assigned to or created by a user."""
        results = db.execute(
            "SELECT * FROM tasks WHERE assignee_id = ? OR creator_id = ? ORDER BY created_at DESC",
            (user_id, user_id),
        )
        tasks = []
        for r in results:
            tasks.append(
                Task(
                    id=r["id"],
                    title=r["title"],
                    description=r["description"],
                    creator_id=r["creator_id"],
                    assignee_id=r["assignee_id"],
                    status=TaskStatus(r["status"]),
                )
            )
        return tasks


class CalendarService:
    """Calendar management service."""

    @staticmethod
    def create_event(
        title: str,
        owner_id: str,
        start_time: datetime,
        end_time: datetime,
        event_type: str = "meeting",
        location: Optional[str] = None,
    ) -> CalendarEvent:
        """Create a new calendar event."""
        event_id = generate_id()
        now = get_timestamp()
        query = """
            INSERT INTO calendar_events (id, title, owner_id, start_time, end_time, event_type, location, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """
        db.execute_insert(
            query,
            (
                event_id,
                title,
                owner_id,
                start_time.isoformat(),
                end_time.isoformat(),
                event_type,
                location,
                now,
                now,
            ),
        )
        return CalendarEvent(
            id=event_id,
            title=title,
            owner_id=owner_id,
            start_time=start_time,
            end_time=end_time,
            event_type=EventType(event_type),
            location=location,
        )

    @staticmethod
    def get_events_for_user(user_id: str) -> List[CalendarEvent]:
        """Get events for a user."""
        results = db.execute(
            "SELECT * FROM calendar_events WHERE owner_id = ? ORDER BY start_time",
            (user_id,),
        )
        events = []
        for r in results:
            events.append(
                CalendarEvent(
                    id=r["id"],
                    title=r["title"],
                    owner_id=r["owner_id"],
                    start_time=datetime.fromisoformat(r["start_time"]),
                    end_time=datetime.fromisoformat(r["end_time"]),
                    event_type=EventType(r["event_type"]),
                    location=r["location"],
                )
            )
        return events


class SheetService:
    """Spreadsheet management service."""

    @staticmethod
    def create_sheet(title: str, owner_id: str) -> Sheet:
        """Create a new spreadsheet."""
        sheet_id = generate_id()
        now = get_timestamp()
        query = """
            INSERT INTO sheets (id, title, owner_id, data, column_headers, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """
        db.execute_insert(query, (sheet_id, title, owner_id, "[]", "[]", now, now))
        return Sheet(id=sheet_id, title=title, owner_id=owner_id)

    @staticmethod
    def add_row(sheet_id: str, row_data: List[Any]) -> bool:
        """Add a row to a spreadsheet."""
        sheet = SheetService.get_sheet(sheet_id)
        if not sheet:
            return False
        sheet.data.append(row_data)
        now = get_timestamp()
        import json

        db.execute_update(
            "UPDATE sheets SET data = ?, updated_at = ? WHERE id = ?",
            (json.dumps(sheet.data), now, sheet_id),
        )
        return True

    @staticmethod
    def get_sheet(sheet_id: str) -> Optional[Sheet]:
        """Get spreadsheet by ID."""
        results = db.execute("SELECT * FROM sheets WHERE id = ?", (sheet_id,))
        if results:
            import json

            r = results[0]
            data = json.loads(r["data"]) if r["data"] else []
            headers = json.loads(r["column_headers"]) if r["column_headers"] else []
            return Sheet(
                id=r["id"],
                title=r["title"],
                owner_id=r["owner_id"],
                data=data,
                column_headers=headers,
            )
        return None


class SlideService:
    """Presentation management service."""

    @staticmethod
    def create_presentation(title: str, owner_id: str) -> Slide:
        """Create a new presentation."""
        slide_id = generate_id()
        now = get_timestamp()
        query = """
            INSERT INTO slides (id, title, owner_id, slides, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?)
        """
        db.execute_insert(query, (slide_id, title, owner_id, "[]", now, now))
        return Slide(id=slide_id, title=title, owner_id=owner_id)

    @staticmethod
    def add_slide(slide_id: str, slide_content: Dict[str, Any]) -> bool:
        """Add a slide to presentation."""
        slide = SlideService.get_presentation(slide_id)
        if not slide:
            return False
        slide.slides.append(slide_content)
        now = get_timestamp()
        import json

        db.execute_update(
            "UPDATE slides SET slides = ?, updated_at = ? WHERE id = ?",
            (json.dumps(slide.slides), now, slide_id),
        )
        return True

    @staticmethod
    def get_presentation(slide_id: str) -> Optional[Slide]:
        """Get presentation by ID."""
        results = db.execute("SELECT * FROM slides WHERE id = ?", (slide_id,))
        if results:
            import json

            r = results[0]
            slides = json.loads(r["slides"]) if r["slides"] else []
            return Slide(
                id=r["id"],
                title=r["title"],
                owner_id=r["owner_id"],
                slides=slides,
            )
        return None


class BaseService:
    """Database-like Base service."""

    @staticmethod
    def create_base(name: str, owner_id: str) -> Base:
        """Create a new base."""
        base_id = generate_id()
        now = get_timestamp()
        query = """
            INSERT INTO bases (id, name, owner_id, tables, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?)
        """
        db.execute_insert(query, (base_id, name, owner_id, "{}", now, now))
        return Base(id=base_id, name=name, owner_id=owner_id)

    @staticmethod
    def create_table(base_id: str, table_name: str) -> bool:
        """Create a table in a base."""
        base = BaseService.get_base(base_id)
        if not base:
            return False
        base.tables[table_name] = []
        now = get_timestamp()
        import json

        db.execute_update(
            "UPDATE bases SET tables = ?, updated_at = ? WHERE id = ?",
            (json.dumps(base.tables), now, base_id),
        )
        return True

    @staticmethod
    def get_base(base_id: str) -> Optional[Base]:
        """Get base by ID."""
        results = db.execute("SELECT * FROM bases WHERE id = ?", (base_id,))
        if results:
            import json

            r = results[0]
            tables = json.loads(r["tables"]) if r["tables"] else {}
            return Base(
                id=r["id"],
                name=r["name"],
                owner_id=r["owner_id"],
                tables=tables,
            )
        return None


class EmailService:
    """Email service."""

    @staticmethod
    def send_email(
        sender_id: str,
        recipients: List[str],
        subject: str,
        body: str,
        cc: Optional[List[str]] = None,
        bcc: Optional[List[str]] = None,
    ) -> Email:
        """Send an email."""
        email_id = generate_id()
        now = get_timestamp()
        query = """
            INSERT INTO emails (id, sender_id, recipients, subject, body, cc, bcc, sent_at, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """
        import json

        db.execute_insert(
            query,
            (
                email_id,
                sender_id,
                json.dumps(recipients),
                subject,
                body,
                json.dumps(cc or []),
                json.dumps(bcc or []),
                now,
                now,
            ),
        )
        return Email(
            id=email_id,
            sender_id=sender_id,
            recipients=recipients,
            subject=subject,
            body=body,
            cc=cc or [],
            bcc=bcc or [],
            sent_at=datetime.fromisoformat(now),
        )


class MeetingService:
    """Meeting/Conference service."""

    @staticmethod
    def create_meeting(
        title: str,
        owner_id: str,
        start_time: datetime,
        end_time: datetime,
        participants: Optional[List[str]] = None,
        description: Optional[str] = None,
    ) -> Meeting:
        """Create a new meeting."""
        meeting_id = generate_id()
        now = get_timestamp()
        query = """
            INSERT INTO meetings (id, title, owner_id, start_time, end_time, description, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """
        db.execute_insert(
            query,
            (
                meeting_id,
                title,
                owner_id,
                start_time.isoformat(),
                end_time.isoformat(),
                description,
                now,
            ),
        )
        return Meeting(
            id=meeting_id,
            title=title,
            owner_id=owner_id,
            start_time=start_time,
            end_time=end_time,
            participants=participants or [],
            description=description,
        )

    @staticmethod
    def get_meeting(meeting_id: str) -> Optional[Meeting]:
        """Get meeting by ID."""
        results = db.execute("SELECT * FROM meetings WHERE id = ?", (meeting_id,))
        if results:
            r = results[0]
            return Meeting(
                id=r["id"],
                title=r["title"],
                owner_id=r["owner_id"],
                start_time=datetime.fromisoformat(r["start_time"]),
                end_time=datetime.fromisoformat(r["end_time"]),
                description=r["description"],
                status=r["status"],
            )
        return None
