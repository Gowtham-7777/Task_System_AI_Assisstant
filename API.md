# API Documentation

## Base URL

```
http://localhost:8000/api
```

## Authentication

Use Basic Authentication with username and password.

Example with curl:

```bash
curl -u username:password http://localhost:8000/api/tasks/
```

## Task Endpoints

### Get All Tasks

```
GET /tasks/
Authorization: Basic base64(username:password)
```

Response:

```json
[
  {
    "id": 1,
    "title": "Prepare presentation",
    "description": "Prepare slides and notes",
    "state": "In Progress",
    "created_at": "2025-01-17T10:30:00Z",
    "updated_at": "2025-01-17T11:00:00Z",
    "valid_next_states": ["Completed"]
  }
]
```

### Create Task

```
POST /tasks/
Authorization: Basic base64(username:password)
Content-Type: application/json

{
  "title": "Prepare presentation",
  "description": "Prepare slides and notes"
}
```

### Get Task by ID

```
GET /tasks/1/
Authorization: Basic base64(username:password)
```

### Update Task

```
PATCH /tasks/1/
Authorization: Basic base64(username:password)
Content-Type: application/json

{
  "title": "Updated title",
  "description": "Updated description"
}
```

### Delete Task

```
DELETE /tasks/1/
Authorization: Basic base64(username:password)
```

### Filter Tasks by State

```
GET /tasks/by_state/?state=In%20Progress
Authorization: Basic base64(username:password)
```

Valid states:

- `Not Started`
- `In Progress`
- `Completed`

### Start Task (Not Started → In Progress)

```
POST /tasks/1/start/
Authorization: Basic base64(username:password)
```

### Complete Task (In Progress → Completed)

```
POST /tasks/1/complete/
Authorization: Basic base64(username:password)
```

### Transition to Specific State

```
POST /tasks/1/transition_state/
Authorization: Basic base64(username:password)
Content-Type: application/json

{
  "new_state": "Completed"
}
```

## Command Endpoint

### Execute Natural Language Command

```
POST /ai/command/
Authorization: Basic base64(username:password)
Content-Type: application/json

{
  "command": "Add task to prepare presentation"
}
```

Response (Success):

```json
{
  "success": true,
  "message": "✓ Created task: \"Prepare presentation\"",
  "task": {
    "id": 1,
    "title": "Prepare presentation",
    "state": "Not Started"
  }
}
```

Response (Error):

```json
{
  "success": false,
  "message": "I could not understand that command. Try commands like: \"add task to prepare presentation\", \"start working on presentation\", \"show all completed tasks\""
}
```

## Example Commands

### Create Tasks

- "Add task to prepare presentation"
- "Create task: buy groceries"
- "New task for project review"

### Start Tasks

- "Start working on presentation"
- "Begin the project review"
- "Resume task groceries"

### Complete Tasks

- "Mark presentation as completed"
- "Finish project review"
- "Done with groceries"

### List Tasks

- "Show all tasks"
- "Display completed tasks"
- "List in progress tasks"
- "Show tasks I haven't started"

### Delete Tasks

- "Delete the presentation task"
- "Remove project review"
- "Drop groceries task"

## Status Codes

- `200 OK` - Successful GET, PATCH
- `201 Created` - Successful POST (create)
- `204 No Content` - Successful DELETE
- `400 Bad Request` - Invalid input or state transition
- `401 Unauthorized` - Missing or invalid credentials
- `404 Not Found` - Resource not found
- `500 Internal Server Error` - Server error

## Error Responses

### Invalid State Transition

```json
{
  "error": "Cannot transition from 'Completed' to 'In Progress'. "
}
```

### Task Not Found

```json
{
  "error": "No task found matching \"nonexistent\""
}
```

### Ambiguous Task Name

```json
{
  "error": "Multiple tasks match \"prep\": \"Prepare presentation\", \"Prepare report\". Be more specific."
}
```
