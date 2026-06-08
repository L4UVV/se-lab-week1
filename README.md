# 📱 Messenger App - All-in-One Collaboration Platform

A comprehensive messenger application like Feishu, QQ, or WeChat with integrated productivity tools.

## Core Features

- **💬 Messenger** - Real-time chat and instant messaging
- **📄 Docs** - Document management with collaboration
- **📊 Base** - Database-like structured data storage
- **📈 Sheets** - Spreadsheet creation and collaboration
- **🎨 Slides** - Presentation creation and management
- **📅 Calendar** - Event scheduling and calendar management
- **📧 Mail** - Email integration
- **✓ Tasks** - Task and todo management
- **🤝 Meetings** - Conference scheduling and meetings
- **📝 Markdown** - Rich text editing and support
- **⚙️ Configuration** - API and system configuration

## Architecture

The application uses a modular architecture with:

- **Models** (`models.py`) - Data models for all entities
- **Database** (`database.py`) - SQLite database layer
- **Services** (`services.py`) - Business logic services for each domain
- **API** (`api.py`) - RESTful JSON API endpoints
- **Web UI** (`webapp.py`) - Browser-based interface
- **CLI** (`larkcli.py`) - Command-line interface

## Installation & Usage

### Start the Web Server

```bash
python -m src.larkcli serve
```

This launches the web application at `http://127.0.0.1:8000/`

### Use the Terminal UI

```bash
python -m src.larkcli ui
```

### Command-Line Examples

#### Create a User

```bash
python -m src.larkcli users create "John Doe" john@example.com
```

#### Create a Conversation

```bash
python -m src.larkcli messenger create-conversation "Team Chat" --participants user1 user2 user3
```

#### Create a Document

```bash
python -m src.larkcli docs create "Q1 Planning"
```

#### Create a Task

```bash
python -m src.larkcli tasks create "Complete project" --assignee user123
```

#### Create a Calendar Event

```bash
python -m src.larkcli calendar create-event "Team Meeting" --start "2024-06-07T10:00:00" --end "2024-06-07T11:00:00"
```

#### Create a Spreadsheet

```bash
python -m src.larkcli sheets create "Sales Report"
```

#### Configuration Management

```bash
# Set a config value
python -m src.larkcli config set app_id abc123
python -m src.larkcli config set app_secret secret-value

# Get a value
python -m src.larkcli config get app_id

# List all values
python -m src.larkcli config list

# Show config summary
python -m src.larkcli config show

# Validate configuration
python -m src.larkcli config validate

# Export configuration
python -m src.larkcli config export config.json

# Import configuration
python -m src.larkcli config import config.json

# Clear all local config
python -m src.larkcli config clear
```

## API Reference

### Base URL
```
http://127.0.0.1:8000/api
```

### User Endpoints

```
POST   /api/users                      - Create user
GET    /api/users                      - List all users
GET    /api/users/<user_id>            - Get user details
```

### Messenger Endpoints

```
POST   /api/conversations              - Create conversation
GET    /api/conversations/<conv_id>    - Get conversation
GET    /api/conversations/<conv_id>/messages  - Get messages
POST   /api/conversations/<conv_id>/messages  - Send message
```

### Document Endpoints

```
POST   /api/documents                  - Create document
GET    /api/documents/<doc_id>         - Get document
PUT    /api/documents/<doc_id>         - Update document
```

### Task Endpoints

```
POST   /api/tasks                      - Create task
GET    /api/users/<user_id>/tasks      - Get user tasks
PUT    /api/tasks/<task_id>            - Update task
```

### Calendar Endpoints

```
POST   /api/events                     - Create event
GET    /api/users/<user_id>/events     - Get user events
```

### Sheet Endpoints

```
POST   /api/sheets                     - Create spreadsheet
GET    /api/sheets/<sheet_id>          - Get spreadsheet
```

### Slide Endpoints

```
POST   /api/slides                     - Create presentation
GET    /api/slides/<slide_id>          - Get presentation
```

### Base Endpoints

```
POST   /api/bases                      - Create base
GET    /api/bases/<base_id>            - Get base
```

### Email Endpoints

```
POST   /api/emails                     - Send email
```

### Meeting Endpoints

```
POST   /api/meetings                   - Create meeting
GET    /api/meetings/<meeting_id>      - Get meeting
```

## API Examples

### Create a User

```bash
curl -X POST http://127.0.0.1:8000/api/users \
  -H "Content-Type: application/json" \
  -d '{
    "name": "John Doe",
    "email": "john@example.com",
    "avatar": "https://example.com/avatar.jpg"
  }'
```

### Send a Message

```bash
curl -X POST http://127.0.0.1:8000/api/conversations/conv123/messages \
  -H "Content-Type: application/json" \
  -d '{
    "sender_id": "user456",
    "content": "Hello, team!",
    "message_type": "text"
  }'
```

### Create a Task

```bash
curl -X POST http://127.0.0.1:8000/api/tasks \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Complete quarterly report",
    "description": "Prepare Q1 financial report",
    "creator_id": "user123",
    "assignee_id": "user456",
    "priority": 2,
    "status": "pending"
  }'
```

### Create a Calendar Event

```bash
curl -X POST http://127.0.0.1:8000/api/events \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Team Standup",
    "owner_id": "user123",
    "start_time": "2024-06-07T09:00:00",
    "end_time": "2024-06-07T09:30:00",
    "location": "Conference Room A"
  }'
```

## Database

The application uses SQLite for data persistence. The database is stored at:

```
~/.messenger_app/app.db
```

The database includes tables for:
- users
- conversations
- conversation_participants
- messages
- documents
- tasks
- calendar_events
- sheets
- slides
- bases
- emails
- meetings
- sharing

### Validate required keys

```bash
python -m src.larkcli config validate
```

### Export config to a file

```bash
python -m src.larkcli config export backup.json
```

### Import config from a file

```bash
python -m src.larkcli config import backup.json
```

### Show config summary and fallback values

```bash
python -m src.larkcli config show
```

### Start the browser-based UI

```bash
python -m src.larkcli serve
```

Then open your browser at:

```text
http://127.0.0.1:8000/
```

## Use case

This tool is useful when you want to keep Lark API credentials separate from code, avoid committing secrets, and validate that your environment has the required keys available.

Example workflow:

1. Use `config set` to store `app_id` and `app_secret` locally.
2. Use `config validate` before running your application.
3. Use `config export` to back up credentials.
4. Use `config import` on another machine or after reinstalling.
5. Use `ui` for a terminal-driven menu or `serve` for a browser-based interface.
