# 🚀 Quick Start Guide - Messenger App

## Installation

The application is ready to use. No additional installation required beyond Python and the existing dependencies.

## Starting the Application

### Web Interface

Start the browser-based web interface with:

```bash
python -m src.larkcli serve
```

This will automatically open your browser at `http://127.0.0.1:8000/`

### Terminal Interface

For an interactive terminal UI:

```bash
python -m src.larkcli ui
```

## Core Workflows

### 1. Create Your First User

```bash
python -m src.larkcli users create "Your Name" "your.email@example.com"
```

**Response:**
```
Created user: abc12345
```

### 2. Start a Conversation

```bash
python -m src.larkcli messenger create-conversation "Team Chat" --participants abc12345 def67890
```

**Response:**
```
Created conversation: conv1234
```

### 3. Create a Document

```bash
python -m src.larkcli docs create "Q1 Planning Document" --owner abc12345
```

### 4. Create a Task

```bash
python -m src.larkcli tasks create "Review quarterly results" --assignee abc12345
```

### 5. Schedule a Meeting

```bash
python -m src.larkcli calendar create-event "Team Standup" --start "2024-06-07T09:00:00" --end "2024-06-07T09:30:00"
```

## Web UI Navigation

Once the web server is running, you can navigate to:

- **Home** (`/`) - Dashboard with all features
- **Messenger** (`/messenger`) - Chat and messaging
- **Docs** (`/docs`) - Document management
- **Tasks** (`/tasks`) - Task management
- **Calendar** (`/calendar`) - Event scheduling
- **Sheets** (`/sheets`) - Spreadsheets
- **Slides** (`/slides`) - Presentations
- **Configuration** (`/config`) - API configuration

## API Usage Examples

### Create a User (API)

```bash
curl -X POST http://127.0.0.1:8000/api/users \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Jane Smith",
    "email": "jane@example.com"
  }'
```

### Send a Message (API)

```bash
curl -X POST http://127.0.0.1:8000/api/conversations/conv1234/messages \
  -H "Content-Type: application/json" \
  -d '{
    "sender_id": "abc12345",
    "content": "Hello team!",
    "message_type": "text"
  }'
```

### Get Conversation Messages (API)

```bash
curl http://127.0.0.1:8000/api/conversations/conv1234/messages
```

### Create a Document (API)

```bash
curl -X POST http://127.0.0.1:8000/api/documents \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Project Plan",
    "owner_id": "abc12345",
    "content": "# Project Overview\n\nThis is our plan...",
    "format": "markdown"
  }'
```

### Create a Task (API)

```bash
curl -X POST http://127.0.0.1:8000/api/tasks \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Write documentation",
    "creator_id": "abc12345",
    "assignee_id": "def67890",
    "priority": 2,
    "status": "pending"
  }'
```

### Create a Calendar Event (API)

```bash
curl -X POST http://127.0.0.1:8000/api/events \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Product Review",
    "owner_id": "abc12345",
    "start_time": "2024-06-15T14:00:00",
    "end_time": "2024-06-15T15:00:00",
    "location": "Conference Room A"
  }'
```

## Configuration Management

### Store API Credentials

```bash
python -m src.larkcli config set app_id your_app_id
python -m src.larkcli config set app_secret your_app_secret
```

### View Configuration

```bash
python -m src.larkcli config show
```

### Validate Configuration

```bash
python -m src.larkcli config validate
```

### Export/Import Config

```bash
# Export
python -m src.larkcli config export my_config.json

# Import
python -m src.larkcli config import my_config.json
```

## Database

All data is persisted in SQLite at:

```
~/.messenger_app/app.db
```

The database is automatically created on first run.

## File Structure

```
src/
├── __init__.py
├── larkcli.py          # Command-line interface
├── webapp.py           # Web server and UI
├── models.py           # Data models
├── database.py         # Database layer
├── services.py         # Business logic
└── api.py             # API endpoints

tests/
├── __init__.py
├── test_larkcli.py     # Original CLI tests
└── test_messenger_app.py  # New feature tests
```

## Troubleshooting

### Port Already in Use

If port 8000 is already in use, the server will fail to start. Either:

1. Close the application using that port
2. Modify the PORT variable in `src/webapp.py`

### Database Issues

If you encounter database issues:

1. Delete `~/.messenger_app/app.db`
2. Run the application again (database will be recreated)

### Import Errors

Make sure you're running from the project root directory:

```bash
cd /path/to/se-lab-week1
python -m src.larkcli --help
```

## Next Steps

1. **Explore the Web UI** - Navigate to different features in the browser
2. **Try the API** - Use curl or Postman to test the API endpoints
3. **Read the Documentation** - See README.md for complete API reference
4. **Run Tests** - Execute `pytest tests/` to validate functionality

## Support

For detailed API documentation, see [README.md](README.md)
For architecture details, see [ARCHITECTURE.md](ARCHITECTURE.md)
