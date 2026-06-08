# 📚 API Documentation - Messenger App

## Base URL

```
http://127.0.0.1:8000/api
```

## Authentication

Currently, the API does not require authentication. All endpoints are publicly accessible.

**⚠️ Note:** This is intended for development/testing only. Production deployment should include proper authentication and authorization.

## Response Format

### Success Response

```json
{
  "resource": {
    "id": "abc123",
    "property": "value",
    ...
  }
}
```

### Error Response

```json
{
  "error": "Error message describing what went wrong"
}
```

## HTTP Status Codes

- `200 OK` - Successful GET/PUT request
- `201 Created` - Successful POST request (resource created)
- `400 Bad Request` - Invalid request parameters
- `404 Not Found` - Resource not found
- `500 Internal Server Error` - Server error

## User Endpoints

### Create User

```http
POST /api/users
Content-Type: application/json

{
  "name": "John Doe",
  "email": "john@example.com",
  "avatar": "https://example.com/avatar.jpg"
}
```

**Response (201):**
```json
{
  "user": {
    "id": "7f9b2c1a",
    "name": "John Doe",
    "email": "john@example.com",
    "avatar": "https://example.com/avatar.jpg",
    "status": "online",
    "created_at": "2024-06-07T10:30:00",
    "updated_at": "2024-06-07T10:30:00"
  }
}
```

### Get User

```http
GET /api/users/{user_id}
```

**Response (200):**
```json
{
  "user": {
    "id": "7f9b2c1a",
    "name": "John Doe",
    "email": "john@example.com",
    "avatar": "https://example.com/avatar.jpg",
    "status": "online",
    "created_at": "2024-06-07T10:30:00",
    "updated_at": "2024-06-07T10:30:00"
  }
}
```

### List Users

```http
GET /api/users
```

**Response (200):**
```json
{
  "users": [
    {
      "id": "7f9b2c1a",
      "name": "John Doe",
      "email": "john@example.com",
      "avatar": "https://example.com/avatar.jpg",
      "status": "online",
      "created_at": "2024-06-07T10:30:00",
      "updated_at": "2024-06-07T10:30:00"
    },
    ...
  ]
}
```

## Messenger Endpoints

### Create Conversation

```http
POST /api/conversations
Content-Type: application/json

{
  "name": "Team Chat",
  "participants": ["7f9b2c1a", "2a5e8f3b"],
  "is_group": true,
  "created_by": "7f9b2c1a"
}
```

**Response (201):**
```json
{
  "conversation": {
    "id": "conv12345",
    "name": "Team Chat",
    "participants": ["7f9b2c1a", "2a5e8f3b"],
    "is_group": true,
    "avatar": null,
    "description": null,
    "created_by": "7f9b2c1a",
    "created_at": "2024-06-07T10:35:00",
    "updated_at": "2024-06-07T10:35:00"
  }
}
```

### Get Conversation

```http
GET /api/conversations/{conversation_id}
```

**Response (200):**
```json
{
  "conversation": {
    "id": "conv12345",
    "name": "Team Chat",
    "participants": ["7f9b2c1a", "2a5e8f3b"],
    "is_group": true,
    "avatar": null,
    "description": null,
    "created_by": "7f9b2c1a",
    "created_at": "2024-06-07T10:35:00",
    "updated_at": "2024-06-07T10:35:00"
  }
}
```

### Send Message

```http
POST /api/conversations/{conversation_id}/messages
Content-Type: application/json

{
  "sender_id": "7f9b2c1a",
  "content": "Hello team!",
  "message_type": "text",
  "attachments": []
}
```

**Message Types:** `text`, `markdown`, `image`, `file`, `voice`, `video`, `card`

**Response (201):**
```json
{
  "message": {
    "id": "msg98765",
    "conversation_id": "conv12345",
    "sender_id": "7f9b2c1a",
    "content": "Hello team!",
    "message_type": "text",
    "attachments": [],
    "reactions": {},
    "edited": false,
    "edited_at": null,
    "created_at": "2024-06-07T10:40:00",
    "deleted": false
  }
}
```

### Get Messages

```http
GET /api/conversations/{conversation_id}/messages?limit=50
```

**Response (200):**
```json
{
  "messages": [
    {
      "id": "msg98765",
      "conversation_id": "conv12345",
      "sender_id": "7f9b2c1a",
      "content": "Hello team!",
      "message_type": "text",
      "attachments": [],
      "reactions": {},
      "edited": false,
      "edited_at": null,
      "created_at": "2024-06-07T10:40:00",
      "deleted": false
    },
    ...
  ]
}
```

## Document Endpoints

### Create Document

```http
POST /api/documents
Content-Type: application/json

{
  "title": "Q1 Report",
  "owner_id": "7f9b2c1a",
  "content": "# Q1 2024 Report\n\nKey metrics...",
  "format": "markdown"
}
```

**Formats:** `markdown`, `html`, `plaintext`

**Response (201):**
```json
{
  "document": {
    "id": "doc54321",
    "title": "Q1 Report",
    "owner_id": "7f9b2c1a",
    "content": "# Q1 2024 Report\n\nKey metrics...",
    "format": "markdown",
    "shared_with": [],
    "version": 1,
    "created_at": "2024-06-07T10:45:00",
    "updated_at": "2024-06-07T10:45:00"
  }
}
```

### Get Document

```http
GET /api/documents/{document_id}
```

**Response (200):**
```json
{
  "document": {
    "id": "doc54321",
    "title": "Q1 Report",
    "owner_id": "7f9b2c1a",
    "content": "# Q1 2024 Report\n\nKey metrics...",
    "format": "markdown",
    "shared_with": [],
    "version": 1,
    "created_at": "2024-06-07T10:45:00",
    "updated_at": "2024-06-07T10:45:00"
  }
}
```

### Update Document

```http
PUT /api/documents/{document_id}
Content-Type: application/json

{
  "content": "# Updated Q1 Report\n\nNew metrics..."
}
```

**Response (200):**
```json
{
  "message": "Document updated"
}
```

## Task Endpoints

### Create Task

```http
POST /api/tasks
Content-Type: application/json

{
  "title": "Complete project documentation",
  "description": "Write comprehensive docs for all features",
  "creator_id": "7f9b2c1a",
  "assignee_id": "2a5e8f3b",
  "priority": 2,
  "due_date": "2024-06-30T23:59:59"
}
```

**Priority:** `0` (low), `1` (medium), `2` (high)
**Status:** `pending`, `in_progress`, `completed`, `cancelled`

**Response (201):**
```json
{
  "task": {
    "id": "task1111",
    "title": "Complete project documentation",
    "description": "Write comprehensive docs for all features",
    "creator_id": "7f9b2c1a",
    "assignee_id": "2a5e8f3b",
    "status": "pending",
    "priority": 2,
    "due_date": "2024-06-30T23:59:59",
    "tags": [],
    "created_at": "2024-06-07T11:00:00",
    "updated_at": "2024-06-07T11:00:00"
  }
}
```

### Get User Tasks

```http
GET /api/users/{user_id}/tasks
```

**Response (200):**
```json
{
  "tasks": [
    {
      "id": "task1111",
      "title": "Complete project documentation",
      "description": "Write comprehensive docs for all features",
      "creator_id": "7f9b2c1a",
      "assignee_id": "2a5e8f3b",
      "status": "pending",
      "priority": 2,
      "due_date": "2024-06-30T23:59:59",
      "tags": [],
      "created_at": "2024-06-07T11:00:00",
      "updated_at": "2024-06-07T11:00:00"
    },
    ...
  ]
}
```

### Update Task

```http
PUT /api/tasks/{task_id}
Content-Type: application/json

{
  "status": "in_progress"
}
```

**Response (200):**
```json
{
  "message": "Task updated"
}
```

## Calendar Endpoints

### Create Event

```http
POST /api/events
Content-Type: application/json

{
  "title": "Team Standup",
  "owner_id": "7f9b2c1a",
  "start_time": "2024-06-10T09:00:00",
  "end_time": "2024-06-10T09:30:00",
  "event_type": "meeting",
  "location": "Conference Room A",
  "description": "Daily team sync"
}
```

**Event Types:** `meeting`, `task`, `reminder`, `birthday`, `holiday`

**Response (201):**
```json
{
  "event": {
    "id": "evt2222",
    "title": "Team Standup",
    "owner_id": "7f9b2c1a",
    "start_time": "2024-06-10T09:00:00",
    "end_time": "2024-06-10T09:30:00",
    "event_type": "meeting",
    "description": "Daily team sync",
    "location": "Conference Room A",
    "attendees": [],
    "reminders": [],
    "recurring": null,
    "created_at": "2024-06-07T11:15:00",
    "updated_at": "2024-06-07T11:15:00"
  }
}
```

### Get User Events

```http
GET /api/users/{user_id}/events
```

**Response (200):**
```json
{
  "events": [
    {
      "id": "evt2222",
      "title": "Team Standup",
      "owner_id": "7f9b2c1a",
      "start_time": "2024-06-10T09:00:00",
      "end_time": "2024-06-10T09:30:00",
      "event_type": "meeting",
      "description": "Daily team sync",
      "location": "Conference Room A",
      "attendees": [],
      "reminders": [],
      "recurring": null,
      "created_at": "2024-06-07T11:15:00",
      "updated_at": "2024-06-07T11:15:00"
    },
    ...
  ]
}
```

## Sheet Endpoints

### Create Sheet

```http
POST /api/sheets
Content-Type: application/json

{
  "title": "Sales Report Q1",
  "owner_id": "7f9b2c1a"
}
```

**Response (201):**
```json
{
  "sheet": {
    "id": "sheet3333",
    "title": "Sales Report Q1",
    "owner_id": "7f9b2c1a",
    "data": [],
    "column_headers": [],
    "shared_with": [],
    "created_at": "2024-06-07T11:30:00",
    "updated_at": "2024-06-07T11:30:00"
  }
}
```

### Get Sheet

```http
GET /api/sheets/{sheet_id}
```

**Response (200):**
```json
{
  "sheet": {
    "id": "sheet3333",
    "title": "Sales Report Q1",
    "owner_id": "7f9b2c1a",
    "data": [
      ["John Doe", "100000", "Active"],
      ["Jane Smith", "150000", "Active"]
    ],
    "column_headers": ["Name", "Revenue", "Status"],
    "shared_with": [],
    "created_at": "2024-06-07T11:30:00",
    "updated_at": "2024-06-07T11:30:00"
  }
}
```

## Slide Endpoints

### Create Presentation

```http
POST /api/slides
Content-Type: application/json

{
  "title": "Q1 Results Presentation",
  "owner_id": "7f9b2c1a"
}
```

**Response (201):**
```json
{
  "presentation": {
    "id": "slide4444",
    "title": "Q1 Results Presentation",
    "owner_id": "7f9b2c1a",
    "slides": [],
    "shared_with": [],
    "current_slide": 0,
    "created_at": "2024-06-07T11:45:00",
    "updated_at": "2024-06-07T11:45:00"
  }
}
```

### Get Presentation

```http
GET /api/slides/{slide_id}
```

**Response (200):**
```json
{
  "presentation": {
    "id": "slide4444",
    "title": "Q1 Results Presentation",
    "owner_id": "7f9b2c1a",
    "slides": [
      {"title": "Title Slide", "content": "Q1 2024 Results"},
      {"title": "Key Metrics", "content": "Revenue: $X..."}
    ],
    "shared_with": [],
    "current_slide": 0,
    "created_at": "2024-06-07T11:45:00",
    "updated_at": "2024-06-07T11:45:00"
  }
}
```

## Base Endpoints

### Create Base

```http
POST /api/bases
Content-Type: application/json

{
  "name": "Customer Database",
  "owner_id": "7f9b2c1a"
}
```

**Response (201):**
```json
{
  "base": {
    "id": "base5555",
    "name": "Customer Database",
    "owner_id": "7f9b2c1a",
    "tables": {},
    "shared_with": [],
    "created_at": "2024-06-07T12:00:00",
    "updated_at": "2024-06-07T12:00:00"
  }
}
```

### Get Base

```http
GET /api/bases/{base_id}
```

**Response (200):**
```json
{
  "base": {
    "id": "base5555",
    "name": "Customer Database",
    "owner_id": "7f9b2c1a",
    "tables": {
      "customers": [
        {"id": 1, "name": "Acme Corp", "status": "active"},
        {"id": 2, "name": "Beta Inc", "status": "inactive"}
      ]
    },
    "shared_with": [],
    "created_at": "2024-06-07T12:00:00",
    "updated_at": "2024-06-07T12:00:00"
  }
}
```

## Email Endpoints

### Send Email

```http
POST /api/emails
Content-Type: application/json

{
  "sender_id": "7f9b2c1a",
  "recipients": ["recipient@example.com"],
  "subject": "Project Update",
  "body": "Here's the latest update...",
  "cc": ["cc@example.com"],
  "bcc": ["bcc@example.com"]
}
```

**Response (201):**
```json
{
  "email": {
    "id": "email6666",
    "sender_id": "7f9b2c1a",
    "recipients": ["recipient@example.com"],
    "subject": "Project Update",
    "body": "Here's the latest update...",
    "attachments": [],
    "cc": ["cc@example.com"],
    "bcc": ["bcc@example.com"],
    "read": false,
    "sent_at": "2024-06-07T12:15:00",
    "created_at": "2024-06-07T12:15:00"
  }
}
```

## Meeting Endpoints

### Create Meeting

```http
POST /api/meetings
Content-Type: application/json

{
  "title": "Product Review",
  "owner_id": "7f9b2c1a",
  "start_time": "2024-06-15T14:00:00",
  "end_time": "2024-06-15T15:00:00",
  "participants": ["7f9b2c1a", "2a5e8f3b"],
  "description": "Review Q2 roadmap"
}
```

**Response (201):**
```json
{
  "meeting": {
    "id": "meet7777",
    "title": "Product Review",
    "owner_id": "7f9b2c1a",
    "start_time": "2024-06-15T14:00:00",
    "end_time": "2024-06-15T15:00:00",
    "participants": ["7f9b2c1a", "2a5e8f3b"],
    "meeting_url": null,
    "description": "Review Q2 roadmap",
    "status": "scheduled",
    "recording_url": null,
    "created_at": "2024-06-07T12:30:00"
  }
}
```

### Get Meeting

```http
GET /api/meetings/{meeting_id}
```

**Response (200):**
```json
{
  "meeting": {
    "id": "meet7777",
    "title": "Product Review",
    "owner_id": "7f9b2c1a",
    "start_time": "2024-06-15T14:00:00",
    "end_time": "2024-06-15T15:00:00",
    "participants": ["7f9b2c1a", "2a5e8f3b"],
    "meeting_url": null,
    "description": "Review Q2 roadmap",
    "status": "scheduled",
    "recording_url": null,
    "created_at": "2024-06-07T12:30:00"
  }
}
```

## Error Examples

### Missing Required Field

```http
POST /api/users
Content-Type: application/json

{
  "name": "John Doe"
}
```

**Response (400):**
```json
{
  "error": "Name and email are required"
}
```

### Resource Not Found

```http
GET /api/users/nonexistent
```

**Response (404):**
```json
{
  "error": "User not found"
}
```

### Server Error

```http
POST /api/documents
Content-Type: application/json

{
  "title": "",
  "owner_id": ""
}
```

**Response (500):**
```json
{
  "error": "Internal server error message"
}
```

## Rate Limiting

Currently not implemented. Production systems should include rate limiting.

## Pagination

Currently not implemented. Endpoints return all results. Pagination should be added for large datasets.

## Filtering & Search

Currently not implemented. Future versions will support filtering and full-text search on messages and documents.
