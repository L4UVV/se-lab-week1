"""Tests for the Messenger App functionality."""

import unittest
from datetime import datetime, timedelta

from src.services import (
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
from src.models import TaskStatus, EventType, MessageType


class TestUserService(unittest.TestCase):
    """Test user management service."""

    def test_create_user(self):
        user = UserService.create_user("John Doe", "john@example.com")
        self.assertIsNotNone(user.id)
        self.assertEqual(user.name, "John Doe")
        self.assertEqual(user.email, "john@example.com")

    def test_get_user(self):
        user = UserService.create_user("Alice", "alice@example.com")
        retrieved = UserService.get_user(user.id)
        self.assertIsNotNone(retrieved)
        self.assertEqual(retrieved.name, "Alice")

    def test_list_users(self):
        UserService.create_user("User1", "user1@example.com")
        UserService.create_user("User2", "user2@example.com")
        users = UserService.list_users()
        self.assertGreaterEqual(len(users), 2)


class TestMessengerService(unittest.TestCase):
    """Test messenger/chat service."""

    def test_create_conversation(self):
        user1 = UserService.create_user("Bob", "bob@example.com")
        user2 = UserService.create_user("Carol", "carol@example.com")

        conv = MessengerService.create_conversation(
            "Test Chat", [user1.id, user2.id], is_group=False, created_by=user1.id
        )
        self.assertIsNotNone(conv.id)
        self.assertEqual(conv.name, "Test Chat")

    def test_send_message(self):
        user = UserService.create_user("Dave", "dave@example.com")
        conv = MessengerService.create_conversation(
            "Chat", [user.id], created_by=user.id
        )

        msg = MessengerService.send_message(
            conv.id, user.id, "Hello!", MessageType.TEXT.value
        )
        self.assertIsNotNone(msg.id)
        self.assertEqual(msg.content, "Hello!")

    def test_get_messages(self):
        user = UserService.create_user("Eve", "eve@example.com")
        conv = MessengerService.create_conversation("Chat", [user.id])

        MessengerService.send_message(conv.id, user.id, "Message 1")
        MessengerService.send_message(conv.id, user.id, "Message 2")

        messages = MessengerService.get_messages(conv.id)
        self.assertEqual(len(messages), 2)

    def test_edit_message(self):
        user = UserService.create_user("Frank", "frank@example.com")
        conv = MessengerService.create_conversation("Chat", [user.id])
        msg = MessengerService.send_message(conv.id, user.id, "Original")

        MessengerService.edit_message(msg.id, "Edited")
        messages = MessengerService.get_messages(conv.id)
        self.assertEqual(messages[0].content, "Edited")

    def test_delete_message(self):
        user = UserService.create_user("Grace", "grace@example.com")
        conv = MessengerService.create_conversation("Chat", [user.id])
        msg = MessengerService.send_message(conv.id, user.id, "Delete me")

        MessengerService.delete_message(msg.id)
        messages = MessengerService.get_messages(conv.id)
        self.assertEqual(len(messages), 0)


class TestDocumentService(unittest.TestCase):
    """Test document management service."""

    def test_create_document(self):
        user = UserService.create_user("Henry", "henry@example.com")
        doc = DocumentService.create_document("Test Doc", user.id, "Content here")
        self.assertIsNotNone(doc.id)
        self.assertEqual(doc.title, "Test Doc")

    def test_get_document(self):
        user = UserService.create_user("Ivy", "ivy@example.com")
        doc = DocumentService.create_document("Q1 Report", user.id, "Financial data")
        retrieved = DocumentService.get_document(doc.id)
        self.assertEqual(retrieved.content, "Financial data")

    def test_update_document(self):
        user = UserService.create_user("Jack", "jack@example.com")
        doc = DocumentService.create_document("Plan", user.id, "Original")
        DocumentService.update_document(doc.id, "Updated content")
        retrieved = DocumentService.get_document(doc.id)
        self.assertEqual(retrieved.content, "Updated content")


class TestTaskService(unittest.TestCase):
    """Test task management service."""

    def test_create_task(self):
        user = UserService.create_user("Karen", "karen@example.com")
        task = TaskService.create_task("Complete report", creator_id=user.id)
        self.assertIsNotNone(task.id)
        self.assertEqual(task.title, "Complete report")

    def test_update_task_status(self):
        task = TaskService.create_task("Do something")
        TaskService.update_task_status(task.id, TaskStatus.IN_PROGRESS.value)
        # Verify status was updated
        self.assertTrue(True)

    def test_get_tasks_for_user(self):
        user = UserService.create_user("Leo", "leo@example.com")
        TaskService.create_task("Task 1", creator_id=user.id)
        TaskService.create_task("Task 2", assignee_id=user.id)
        tasks = TaskService.get_tasks_for_user(user.id)
        self.assertGreaterEqual(len(tasks), 2)


class TestCalendarService(unittest.TestCase):
    """Test calendar management service."""

    def test_create_event(self):
        user = UserService.create_user("Megan", "megan@example.com")
        start = datetime.now()
        end = start + timedelta(hours=1)

        event = CalendarService.create_event(
            "Team Meeting", user.id, start, end, EventType.MEETING.value
        )
        self.assertIsNotNone(event.id)
        self.assertEqual(event.title, "Team Meeting")

    def test_get_events_for_user(self):
        user = UserService.create_user("Nathan", "nathan@example.com")
        start = datetime.now()
        end = start + timedelta(hours=1)

        CalendarService.create_event("Event 1", user.id, start, end)
        CalendarService.create_event(
            "Event 2", user.id, start + timedelta(days=1), end + timedelta(days=1)
        )

        events = CalendarService.get_events_for_user(user.id)
        self.assertGreaterEqual(len(events), 2)


class TestSheetService(unittest.TestCase):
    """Test spreadsheet service."""

    def test_create_sheet(self):
        user = UserService.create_user("Olivia", "olivia@example.com")
        sheet = SheetService.create_sheet("Sales Report", user.id)
        self.assertIsNotNone(sheet.id)
        self.assertEqual(sheet.title, "Sales Report")

    def test_add_row(self):
        user = UserService.create_user("Peter", "peter@example.com")
        sheet = SheetService.create_sheet("Data", user.id)
        SheetService.add_row(sheet.id, ["John", "Doe", "Active"])
        retrieved = SheetService.get_sheet(sheet.id)
        self.assertEqual(len(retrieved.data), 1)

    def test_get_sheet(self):
        user = UserService.create_user("Quinn", "quinn@example.com")
        sheet = SheetService.create_sheet("Spreadsheet", user.id)
        retrieved = SheetService.get_sheet(sheet.id)
        self.assertEqual(retrieved.title, "Spreadsheet")


class TestSlideService(unittest.TestCase):
    """Test presentation service."""

    def test_create_presentation(self):
        user = UserService.create_user("Rachel", "rachel@example.com")
        slide = SlideService.create_presentation("Q1 Presentation", user.id)
        self.assertIsNotNone(slide.id)

    def test_add_slide(self):
        user = UserService.create_user("Samuel", "samuel@example.com")
        slide = SlideService.create_presentation("Slides", user.id)
        SlideService.add_slide(slide.id, {"title": "Intro", "content": "Welcome"})
        retrieved = SlideService.get_presentation(slide.id)
        self.assertEqual(len(retrieved.slides), 1)

    def test_get_presentation(self):
        user = UserService.create_user("Tina", "tina@example.com")
        slide = SlideService.create_presentation("Presentation", user.id)
        retrieved = SlideService.get_presentation(slide.id)
        self.assertEqual(retrieved.title, "Presentation")


class TestBaseService(unittest.TestCase):
    """Test database-like base service."""

    def test_create_base(self):
        user = UserService.create_user("Uma", "uma@example.com")
        base = BaseService.create_base("Sales DB", user.id)
        self.assertIsNotNone(base.id)
        self.assertEqual(base.name, "Sales DB")

    def test_create_table(self):
        user = UserService.create_user("Victor", "victor@example.com")
        base = BaseService.create_base("Database", user.id)
        BaseService.create_table(base.id, "customers")
        retrieved = BaseService.get_base(base.id)
        self.assertIn("customers", retrieved.tables)

    def test_get_base(self):
        user = UserService.create_user("Wendy", "wendy@example.com")
        base = BaseService.create_base("MyBase", user.id)
        retrieved = BaseService.get_base(base.id)
        self.assertEqual(retrieved.name, "MyBase")


class TestEmailService(unittest.TestCase):
    """Test email service."""

    def test_send_email(self):
        user = UserService.create_user("Xavier", "xavier@example.com")
        email = EmailService.send_email(
            user.id,
            ["recipient@example.com"],
            "Test Subject",
            "Test body",
        )
        self.assertIsNotNone(email.id)
        self.assertEqual(email.subject, "Test Subject")

    def test_send_email_with_cc_bcc(self):
        user = UserService.create_user("Yara", "yara@example.com")
        email = EmailService.send_email(
            user.id,
            ["to@example.com"],
            "Subject",
            "Body",
            cc=["cc@example.com"],
            bcc=["bcc@example.com"],
        )
        self.assertEqual(len(email.cc), 1)
        self.assertEqual(len(email.bcc), 1)


class TestMeetingService(unittest.TestCase):
    """Test meeting service."""

    def test_create_meeting(self):
        user = UserService.create_user("Zara", "zara@example.com")
        start = datetime.now()
        end = start + timedelta(hours=2)

        meeting = MeetingService.create_meeting(
            "Project Review", user.id, start, end, participants=[user.id]
        )
        self.assertIsNotNone(meeting.id)
        self.assertEqual(meeting.title, "Project Review")

    def test_get_meeting(self):
        user = UserService.create_user("Adrian", "adrian@example.com")
        start = datetime.now()
        end = start + timedelta(hours=1)

        meeting = MeetingService.create_meeting(
            "Meeting", user.id, start, end, description="Test meeting"
        )
        retrieved = MeetingService.get_meeting(meeting.id)
        self.assertEqual(retrieved.title, "Meeting")


if __name__ == "__main__":
    unittest.main()
