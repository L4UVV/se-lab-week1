"""Database layer for the messaging app."""

import json
import sqlite3
from pathlib import Path
from typing import Dict, List, Optional, Any
from datetime import datetime
import uuid
import os
import sys

# Default persistent database location
DATABASE_DIR = Path.home() / ".messenger_app"
DATABASE_FILE = DATABASE_DIR / "app.db"


class Database:
    """SQLite database manager."""

    def __init__(self, db_path: Path = DATABASE_FILE):
        # Allow running a fast, isolated in-memory DB when under pytest
        running_under_pytest = "PYTEST_CURRENT_TEST" in os.environ or "pytest" in sys.modules

        if running_under_pytest:
            # Use a shared in-memory database for the lifetime of this Database instance
            self._in_memory = True
            # Create a shared in-memory DB URI so multiple connections see the same DB
            self._conn = sqlite3.connect("file::memory:?cache=shared", uri=True, check_same_thread=False)
            self._conn.row_factory = sqlite3.Row
            self.db_path = None
            self.init_db()
        else:
            self._in_memory = False
            self.db_path = db_path
            self.db_path.parent.mkdir(parents=True, exist_ok=True)
            self._conn = None
            self.init_db()

    def get_connection(self):
        """Get a database connection."""
        if self._in_memory:
            return self._conn
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def init_db(self) -> None:
        """Initialize database tables."""
        conn = self.get_connection()
        cursor = conn.cursor()

        # Users table
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                avatar TEXT,
                status TEXT DEFAULT 'online',
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
        """
        )

        # Conversations table
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS conversations (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                is_group BOOLEAN DEFAULT 0,
                avatar TEXT,
                description TEXT,
                created_by TEXT,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
        """
        )

        # Conversation participants
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS conversation_participants (
                conversation_id TEXT NOT NULL,
                user_id TEXT NOT NULL,
                joined_at TEXT NOT NULL,
                PRIMARY KEY (conversation_id, user_id),
                FOREIGN KEY (conversation_id) REFERENCES conversations(id),
                FOREIGN KEY (user_id) REFERENCES users(id)
            )
        """
        )

        # Messages table
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS messages (
                id TEXT PRIMARY KEY,
                conversation_id TEXT NOT NULL,
                sender_id TEXT NOT NULL,
                content TEXT NOT NULL,
                message_type TEXT DEFAULT 'text',
                edited BOOLEAN DEFAULT 0,
                edited_at TEXT,
                deleted BOOLEAN DEFAULT 0,
                created_at TEXT NOT NULL,
                FOREIGN KEY (conversation_id) REFERENCES conversations(id),
                FOREIGN KEY (sender_id) REFERENCES users(id)
            )
        """
        )

        # Documents table
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS documents (
                id TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                owner_id TEXT NOT NULL,
                content TEXT NOT NULL,
                format TEXT DEFAULT 'markdown',
                version INTEGER DEFAULT 1,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                FOREIGN KEY (owner_id) REFERENCES users(id)
            )
        """
        )

        # Tasks table
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS tasks (
                id TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                description TEXT,
                creator_id TEXT,
                assignee_id TEXT,
                status TEXT DEFAULT 'pending',
                priority INTEGER DEFAULT 0,
                due_date TEXT,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                FOREIGN KEY (creator_id) REFERENCES users(id),
                FOREIGN KEY (assignee_id) REFERENCES users(id)
            )
        """
        )

        # Calendar events table
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS calendar_events (
                id TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                owner_id TEXT NOT NULL,
                start_time TEXT NOT NULL,
                end_time TEXT NOT NULL,
                event_type TEXT DEFAULT 'meeting',
                description TEXT,
                location TEXT,
                recurring TEXT,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                FOREIGN KEY (owner_id) REFERENCES users(id)
            )
        """
        )

        # Sheets table
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS sheets (
                id TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                owner_id TEXT NOT NULL,
                data TEXT,
                column_headers TEXT,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                FOREIGN KEY (owner_id) REFERENCES users(id)
            )
        """
        )

        # Slides table
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS slides (
                id TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                owner_id TEXT NOT NULL,
                slides TEXT,
                current_slide INTEGER DEFAULT 0,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                FOREIGN KEY (owner_id) REFERENCES users(id)
            )
        """
        )

        # Base (database) table
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS bases (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                owner_id TEXT NOT NULL,
                tables TEXT,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                FOREIGN KEY (owner_id) REFERENCES users(id)
            )
        """
        )

        # Emails table
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS emails (
                id TEXT PRIMARY KEY,
                sender_id TEXT NOT NULL,
                recipients TEXT NOT NULL,
                subject TEXT NOT NULL,
                body TEXT NOT NULL,
                cc TEXT,
                bcc TEXT,
                read BOOLEAN DEFAULT 0,
                sent_at TEXT,
                created_at TEXT NOT NULL,
                FOREIGN KEY (sender_id) REFERENCES users(id)
            )
        """
        )

        # Meetings table
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS meetings (
                id TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                owner_id TEXT NOT NULL,
                start_time TEXT NOT NULL,
                end_time TEXT NOT NULL,
                meeting_url TEXT,
                description TEXT,
                status TEXT DEFAULT 'scheduled',
                recording_url TEXT,
                created_at TEXT NOT NULL,
                FOREIGN KEY (owner_id) REFERENCES users(id)
            )
        """
        )

        # Sharing table (for shared access to docs, sheets, etc.)
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS sharing (
                id TEXT PRIMARY KEY,
                resource_type TEXT NOT NULL,
                resource_id TEXT NOT NULL,
                user_id TEXT NOT NULL,
                permission TEXT DEFAULT 'view',
                created_at TEXT NOT NULL,
                FOREIGN KEY (user_id) REFERENCES users(id)
            )
        """
        )

        conn.commit()
        if not getattr(self, "_in_memory", False):
            conn.close()

    def execute(self, query: str, params: tuple = ()) -> List[Dict]:
        """Execute a query and return results."""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute(query, params)
        conn.commit()
        results = [dict(row) for row in cursor.fetchall()]
        if not self._in_memory:
            conn.close()
        return results

    def execute_insert(self, query: str, params: tuple = ()) -> str:
        """Execute an insert query and return the last row ID."""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute(query, params)
        conn.commit()
        last = str(cursor.lastrowid)
        if not self._in_memory:
            conn.close()
        return last

    def execute_update(self, query: str, params: tuple = ()) -> int:
        """Execute an update query and return rows affected."""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute(query, params)
        conn.commit()
        rows_affected = cursor.rowcount
        if not self._in_memory:
            conn.close()
        return rows_affected

    def close(self) -> None:
        """Close the database connection."""
        if self._in_memory and self._conn:
            self._conn.close()
            self._conn = None


# Global database instance
db = Database()


def generate_id() -> str:
    """Generate a unique ID."""
    return str(uuid.uuid4())[:8]


def get_timestamp() -> str:
    """Get current timestamp in ISO format."""
    return datetime.now().isoformat()
