"""Data models for the messaging app."""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional, List, Dict, Any
from enum import Enum


class MessageType(Enum):
    """Types of messages supported."""
    TEXT = "text"
    MARKDOWN = "markdown"
    IMAGE = "image"
    FILE = "file"
    VOICE = "voice"
    VIDEO = "video"
    CARD = "card"


class TaskStatus(Enum):
    """Task status enumeration."""
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class EventType(Enum):
    """Event types for calendar."""
    MEETING = "meeting"
    TASK = "task"
    REMINDER = "reminder"
    BIRTHDAY = "birthday"
    HOLIDAY = "holiday"


@dataclass
class User:
    """User model."""
    id: str
    name: str
    email: str
    avatar: Optional[str] = None
    status: str = "online"  # online, offline, away, busy
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "name": self.name,
            "email": self.email,
            "avatar": self.avatar,
            "status": self.status,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
        }


@dataclass
class Message:
    """Message model."""
    id: str
    conversation_id: str
    sender_id: str
    content: str
    message_type: MessageType = MessageType.TEXT
    attachments: List[str] = field(default_factory=list)
    reactions: Dict[str, List[str]] = field(default_factory=dict)
    edited: bool = False
    edited_at: Optional[datetime] = None
    created_at: datetime = field(default_factory=datetime.now)
    deleted: bool = False

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "conversation_id": self.conversation_id,
            "sender_id": self.sender_id,
            "content": self.content,
            "message_type": self.message_type.value,
            "attachments": self.attachments,
            "reactions": self.reactions,
            "edited": self.edited,
            "edited_at": self.edited_at.isoformat() if self.edited_at else None,
            "created_at": self.created_at.isoformat(),
            "deleted": self.deleted,
        }


@dataclass
class Conversation:
    """Conversation/Chat model."""
    id: str
    name: str
    participants: List[str]
    is_group: bool = False
    avatar: Optional[str] = None
    description: Optional[str] = None
    created_by: Optional[str] = None
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "name": self.name,
            "participants": self.participants,
            "is_group": self.is_group,
            "avatar": self.avatar,
            "description": self.description,
            "created_by": self.created_by,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
        }


@dataclass
class Document:
    """Document model."""
    id: str
    title: str
    owner_id: str
    content: str
    format: str = "markdown"  # markdown, html, plaintext
    shared_with: List[str] = field(default_factory=list)
    version: int = 1
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "title": self.title,
            "owner_id": self.owner_id,
            "content": self.content,
            "format": self.format,
            "shared_with": self.shared_with,
            "version": self.version,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
        }


@dataclass
class Task:
    """Task model."""
    id: str
    title: str
    description: Optional[str] = None
    creator_id: Optional[str] = None
    assignee_id: Optional[str] = None
    status: TaskStatus = TaskStatus.PENDING
    priority: int = 0  # 0: low, 1: medium, 2: high
    due_date: Optional[datetime] = None
    tags: List[str] = field(default_factory=list)
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "creator_id": self.creator_id,
            "assignee_id": self.assignee_id,
            "status": self.status.value,
            "priority": self.priority,
            "due_date": self.due_date.isoformat() if self.due_date else None,
            "tags": self.tags,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
        }


@dataclass
class CalendarEvent:
    """Calendar event model."""
    id: str
    title: str
    owner_id: str
    start_time: datetime
    end_time: datetime
    event_type: EventType = EventType.MEETING
    description: Optional[str] = None
    location: Optional[str] = None
    attendees: List[str] = field(default_factory=list)
    reminders: List[int] = field(default_factory=list)  # minutes before
    recurring: Optional[str] = None  # daily, weekly, monthly
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "title": self.title,
            "owner_id": self.owner_id,
            "start_time": self.start_time.isoformat(),
            "end_time": self.end_time.isoformat(),
            "event_type": self.event_type.value,
            "description": self.description,
            "location": self.location,
            "attendees": self.attendees,
            "reminders": self.reminders,
            "recurring": self.recurring,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
        }


@dataclass
class Sheet:
    """Spreadsheet model."""
    id: str
    title: str
    owner_id: str
    data: List[List[Any]] = field(default_factory=list)
    column_headers: List[str] = field(default_factory=list)
    shared_with: List[str] = field(default_factory=list)
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "title": self.title,
            "owner_id": self.owner_id,
            "data": self.data,
            "column_headers": self.column_headers,
            "shared_with": self.shared_with,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
        }


@dataclass
class Slide:
    """Slide presentation model."""
    id: str
    title: str
    owner_id: str
    slides: List[Dict[str, Any]] = field(default_factory=list)
    shared_with: List[str] = field(default_factory=list)
    current_slide: int = 0
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "title": self.title,
            "owner_id": self.owner_id,
            "slides": self.slides,
            "shared_with": self.shared_with,
            "current_slide": self.current_slide,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
        }


@dataclass
class Base:
    """Database-like Base model."""
    id: str
    name: str
    owner_id: str
    tables: Dict[str, List[Dict[str, Any]]] = field(default_factory=dict)
    shared_with: List[str] = field(default_factory=list)
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "name": self.name,
            "owner_id": self.owner_id,
            "tables": self.tables,
            "shared_with": self.shared_with,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
        }


@dataclass
class Email:
    """Email model."""
    id: str
    sender_id: str
    recipients: List[str]
    subject: str
    body: str
    attachments: List[str] = field(default_factory=list)
    cc: List[str] = field(default_factory=list)
    bcc: List[str] = field(default_factory=list)
    read: bool = False
    sent_at: Optional[datetime] = None
    created_at: datetime = field(default_factory=datetime.now)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "sender_id": self.sender_id,
            "recipients": self.recipients,
            "subject": self.subject,
            "body": self.body,
            "attachments": self.attachments,
            "cc": self.cc,
            "bcc": self.bcc,
            "read": self.read,
            "sent_at": self.sent_at.isoformat() if self.sent_at else None,
            "created_at": self.created_at.isoformat(),
        }


@dataclass
class Meeting:
    """Meeting/Conference model."""
    id: str
    title: str
    owner_id: str
    start_time: datetime
    end_time: datetime
    participants: List[str] = field(default_factory=list)
    meeting_url: Optional[str] = None
    description: Optional[str] = None
    status: str = "scheduled"  # scheduled, ongoing, completed, cancelled
    recording_url: Optional[str] = None
    created_at: datetime = field(default_factory=datetime.now)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "title": self.title,
            "owner_id": self.owner_id,
            "start_time": self.start_time.isoformat(),
            "end_time": self.end_time.isoformat(),
            "participants": self.participants,
            "meeting_url": self.meeting_url,
            "description": self.description,
            "status": self.status,
            "recording_url": self.recording_url,
            "created_at": self.created_at.isoformat(),
        }
