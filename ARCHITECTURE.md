# 🏗️ Architecture - Messenger App

## System Overview

```
┌─────────────────────────────────────────────────────────┐
│                   Client Layer                          │
├─────────────────────────────────────────────────────────┤
│  Web UI (webapp.py) │ CLI (larkcli.py) │ API Clients   │
└─────────────────┬───────────────────────────────────────┘
                  │ HTTP / JSON / CLI Args
┌─────────────────┴───────────────────────────────────────┐
│                   API Layer                             │
├─────────────────────────────────────────────────────────┤
│              APIHandler (api.py)                        │
│  - Request parsing and validation                      │
│  - Response formatting                                │
│  - Error handling                                      │
└─────────────────┬───────────────────────────────────────┘
                  │
┌─────────────────┴───────────────────────────────────────┐
│              Business Logic Layer                       │
├─────────────────────────────────────────────────────────┤
│  Service Classes (services.py)                         │
│  - UserService           - DocumentService             │
│  - MessengerService      - TaskService                 │
│  - CalendarService       - SheetService                │
│  - SlideService          - BaseService                 │
│  - EmailService          - MeetingService              │
└─────────────────┬───────────────────────────────────────┘
                  │ SQL Queries
┌─────────────────┴───────────────────────────────────────┐
│              Data Layer                                │
├─────────────────────────────────────────────────────────┤
│              Database (database.py)                    │
│  - SQLite Connection Management                       │
│  - Query Execution                                    │
│  - Schema Management                                  │
└─────────────────┬───────────────────────────────────────┘
                  │ SQL
┌─────────────────┴───────────────────────────────────────┐
│            SQLite Database                             │
│  ~/.messenger_app/app.db                              │
└─────────────────────────────────────────────────────────┘
```

## Module Responsibilities

### 1. Models (models.py)

**Purpose:** Define all data structures and entities

**Key Classes:**
- `User` - User account information
- `Message` - Chat messages
- `Conversation` - Chat rooms/threads
- `Document` - Text documents
- `Task` - Work items with assignments
- `CalendarEvent` - Scheduled events
- `Sheet` - Spreadsheets
- `Slide` - Presentation slides
- `Base` - Database-like structures
- `Email` - Email messages
- `Meeting` - Conference/meeting scheduling

**Key Enums:**
- `MessageType` - Text, Markdown, Image, File, Voice, Video, Card
- `TaskStatus` - Pending, In Progress, Completed, Cancelled
- `EventType` - Meeting, Task, Reminder, Birthday, Holiday

**Features:**
- Immutable dataclass-based models
- Built-in `to_dict()` serialization
- Timestamp tracking
- Type safety

### 2. Database (database.py)

**Purpose:** Handle persistent storage and data access

**Key Components:**

#### Database Class
```python
class Database:
    - __init__(db_path)      # Initialize SQLite connection
    - get_connection()        # Get DB connection
    - init_db()              # Create tables
    - execute()              # Execute SELECT queries
    - execute_insert()       # Execute INSERT queries
    - execute_update()       # Execute UPDATE queries
```

**Schema:**
- 13 tables for different entities
- Foreign key relationships
- Proper indexing on common queries
- Transaction management

**Global Instance:**
```python
db = Database()  # Singleton instance
```

### 3. Services (services.py)

**Purpose:** Implement business logic for each domain

**Service Classes:**

#### UserService
- `create_user(name, email, avatar)`
- `get_user(user_id)`
- `list_users()`
- `update_user_status(user_id, status)`

#### MessengerService
- `create_conversation(name, participants, is_group, created_by)`
- `get_conversation(conv_id)`
- `send_message(conv_id, sender_id, content, message_type, attachments)`
- `get_messages(conv_id, limit)`
- `edit_message(message_id, new_content)`
- `delete_message(message_id)`

#### DocumentService
- `create_document(title, owner_id, content, format)`
- `get_document(doc_id)`
- `update_document(doc_id, content)`

#### TaskService
- `create_task(title, creator_id, assignee_id, description)`
- `update_task_status(task_id, status)`
- `get_tasks_for_user(user_id)`

#### CalendarService
- `create_event(title, owner_id, start_time, end_time, event_type, location)`
- `get_events_for_user(user_id)`

#### SheetService
- `create_sheet(title, owner_id)`
- `get_sheet(sheet_id)`
- `add_row(sheet_id, row_data)`

#### SlideService
- `create_presentation(title, owner_id)`
- `get_presentation(slide_id)`
- `add_slide(slide_id, slide_content)`

#### BaseService
- `create_base(name, owner_id)`
- `get_base(base_id)`
- `create_table(base_id, table_name)`

#### EmailService
- `send_email(sender_id, recipients, subject, body, cc, bcc)`

#### MeetingService
- `create_meeting(title, owner_id, start_time, end_time, participants, description)`
- `get_meeting(meeting_id)`

### 4. API Handler (api.py)

**Purpose:** Expose services through HTTP endpoints

**Key Class:**
```python
class APIHandler:
    # User endpoints
    + create_user(data)
    + get_user(user_id)
    + list_users()
    
    # Messenger endpoints
    + create_conversation(data)
    + send_message(conv_id, data)
    + get_messages(conv_id)
    
    # Document endpoints
    + create_document(data)
    + get_document(doc_id)
    + update_document(doc_id, data)
    
    # Task endpoints
    + create_task(data)
    + get_user_tasks(user_id)
    + update_task(task_id, data)
    
    # Calendar endpoints
    + create_event(data)
    + get_user_events(user_id)
    
    # Sheet endpoints
    + create_sheet(data)
    + get_sheet(sheet_id)
    
    # Slide endpoints
    + create_presentation(data)
    + get_presentation(slide_id)
    
    # Base endpoints
    + create_base(data)
    + get_base(base_id)
    
    # Email endpoints
    + send_email(data)
    
    # Meeting endpoints
    + create_meeting(data)
    + get_meeting(meeting_id)
```

**Response Format:**
```json
{
    "resource": {...},
    "status": 200
}
```

### 5. Web Application (webapp.py)

**Purpose:** Provide web UI and HTTP request routing

**Key Features:**

#### HTTP Methods
- `do_GET()` - Handle GET requests
- `do_POST()` - Handle POST/form requests

#### Routing
- `/` - Home dashboard
- `/api/*` - API endpoints
- `/messenger` - Messenger feature
- `/docs` - Documents feature
- `/tasks` - Tasks feature
- `/calendar` - Calendar feature
- `/sheets` - Sheets feature
- `/slides` - Slides feature
- `/config` - Configuration management

#### Response Handling
- `respond()` - Send HTML responses
- `respond_json()` - Send JSON API responses

#### Rendering
- `render_home()` - Dashboard
- `render_messenger()` - Messenger UI
- `render_docs()` - Documents UI
- `render_tasks()` - Tasks UI
- `render_calendar()` - Calendar UI
- `render_sheets()` - Sheets UI
- `render_slides()` - Slides UI
- `render_app_page()` - Generic app page
- `render_page()` - Base page template

### 6. Command-Line Interface (larkcli.py)

**Purpose:** Provide terminal-based access

**Commands:**
```
config                  - Configuration management
  set <key> <value>
  get <key>
  list
  delete <key>
  show
  validate
  export <path>
  import <path>
  clear

users                   - User management
  create <name> <email>

messenger               - Messenger operations
  create-conversation <name> --participants [users...]

docs                    - Document operations
  create <title> --owner [id]

tasks                   - Task operations
  create <title> --assignee [id]

calendar                - Calendar operations
  create-event <title> --start [time] --end [time]

sheets                  - Sheet operations
  create <title> --owner [id]

ui                      - Interactive terminal UI
serve                   - Start web server
```

## Data Flow Examples

### Creating and Sending a Message

```
User Input (CLI/API)
    ↓
APIHandler.send_message()
    ↓
MessengerService.send_message()
    ↓
Database.execute_insert()
    ↓
SQLite INSERT
    ↓
Message stored in DB
    ↓
Response to user
```

### Getting Tasks for User

```
User Request
    ↓
APIHandler.get_user_tasks()
    ↓
TaskService.get_tasks_for_user()
    ↓
Database.execute() [SELECT]
    ↓
SQLite Query
    ↓
Rows → Task objects
    ↓
JSON response
```

## Database Schema

### Core Tables

```sql
users (id, name, email, avatar, status, created_at, updated_at)
conversations (id, name, is_group, avatar, description, created_by, created_at, updated_at)
conversation_participants (conversation_id, user_id, joined_at)
messages (id, conversation_id, sender_id, content, message_type, edited, edited_at, deleted, created_at)
documents (id, title, owner_id, content, format, version, created_at, updated_at)
tasks (id, title, description, creator_id, assignee_id, status, priority, due_date, created_at, updated_at)
calendar_events (id, title, owner_id, start_time, end_time, event_type, description, location, recurring, created_at, updated_at)
sheets (id, title, owner_id, data, column_headers, created_at, updated_at)
slides (id, title, owner_id, slides, current_slide, created_at, updated_at)
bases (id, name, owner_id, tables, created_at, updated_at)
emails (id, sender_id, recipients, subject, body, cc, bcc, read, sent_at, created_at)
meetings (id, title, owner_id, start_time, end_time, meeting_url, description, status, recording_url, created_at)
sharing (id, resource_type, resource_id, user_id, permission, created_at)
```

## Design Patterns

### 1. Singleton Pattern
- Database class maintains single instance
- Global `db` object for all data access

### 2. Service Layer Pattern
- Business logic separated from data access
- Services encapsulate domain logic
- Each domain has its own service class

### 3. Data Transfer Object (DTO)
- Models act as DTOs
- `to_dict()` for serialization
- Type-safe data passing

### 4. Repository Pattern
- Database class acts as repository
- Abstraction over SQL queries
- Easy to swap implementations

### 5. Factory Pattern
- `generate_id()` - Generate unique IDs
- `get_timestamp()` - Generate timestamps
- Centralized ID and timestamp generation

## Error Handling

### Service Layer
- Raises `ValueError` for validation errors
- Raises `FileNotFoundError` for missing resources
- Returns `None` for not found (GET operations)
- Returns `False` for failed operations

### API Layer
- Returns appropriate HTTP status codes
  - 201: Created
  - 200: Success
  - 400: Bad Request
  - 404: Not Found
  - 500: Server Error
- JSON error responses with descriptive messages

### CLI Layer
- Returns exit codes
  - 0: Success
  - 1: Not found / validation failure
  - 2: Error / exception

## Scalability Considerations

### Current Architecture (Single SQLite)
- Good for: Development, testing, small deployments
- Suitable for: < 10,000 users, < 100,000 messages

### Future Improvements
1. **PostgreSQL Migration** - Better concurrency, replication
2. **Caching Layer** - Redis for hot data
3. **Message Queue** - RabbitMQ for async operations
4. **Microservices** - Split services by domain
5. **API Gateway** - Load balancing, rate limiting
6. **Elasticsearch** - Full-text search on messages/docs
7. **Sharding** - Distribute by user ID or date

## Security Considerations

### Current Implementation
- No authentication/authorization
- No encryption at rest
- No TLS/HTTPS
- Plain text storage

### Recommendations for Production
1. **Authentication** - JWT or OAuth2
2. **Authorization** - Role-based access control (RBAC)
3. **Encryption** - TLS for transport, encryption at rest
4. **Input Validation** - Sanitize all inputs
5. **Rate Limiting** - Prevent abuse
6. **Audit Logging** - Track all changes
7. **Data Backup** - Regular backups and recovery

## Testing Strategy

### Unit Tests (test_messenger_app.py)
- Test each service class
- Test database operations
- Test model serialization
- ~30+ test cases

### Integration Tests (future)
- Test API endpoints
- Test complete workflows
- Test database transactions

### End-to-End Tests (future)
- Test CLI commands
- Test web UI flows
- Test API client libraries
