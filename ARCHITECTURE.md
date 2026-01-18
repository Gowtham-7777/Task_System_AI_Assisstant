# Architecture & Design Document

## System Overview

This document provides a detailed explanation of the Task Management System's architecture, design decisions, and component interactions.

## Design Goals

1. Clarity: Easy to understand and modify
2. Separation of Concerns: Each component has a single responsibility
3. Correctness: Business logic enforced consistently
4. Testability: Components can be tested independently
5. Maintainability: Clear code structure and documentation

## Layered Architecture

```
┌─────────────────────────────────────────────────────┐
│         Presentation Layer (React)                  │
│  • User Interface Components                        │
│  • Task Display & Forms                             │
│  • Command Interface                                │
└─────────────────┬───────────────────────────────────┘
                  │ HTTP/REST
                  ▼
┌─────────────────────────────────────────────────────┐
│         API Layer (Django REST)                     │
│  • TaskViewSet - CRUD endpoints                     │
│  • AICommandView - NLP endpoints                    │
│  • Authentication & Authorization                  │
└─────────────────┬───────────────────────────────────┘
                  │
                  ▼
┌─────────────────────────────────────────────────────┐
│      Application/Business Logic Layer               │
│  ┌───────────────────────────────────────────────┐  │
│  │ TaskStateMachine (Core)                       │  │
│  │ • Validates state transitions                 │  │
│  │ • Enforces business rules                     │  │
│  │ • NO UI or AI knowledge                       │  │
│  └───────────────────────────────────────────────┘  │
│  ┌───────────────────────────────────────────────┐  │
│  │ CommandProcessor (Untrusted)                │  │
│  │ • Routes commands to business logic          │  │
│  │ • Validates all inputs                       │  │
│  │ • Handles errors gracefully                  │  │
│  └───────────────────────────────────────────────┘  │
│  ┌───────────────────────────────────────────────┐  │
│  │ IntentParser (Untrusted)                      │  │
│  │ • Regex-based NLP                             │  │
│  │ • Extracts intent & parameters                │  │
│  │ • Simple, deterministic                       │  │
│  └───────────────────────────────────────────────┘  │
└─────────────────┬───────────────────────────────────┘
                  │ ORM
                  ▼
┌─────────────────────────────────────────────────────┐
│         Data Access Layer (Django ORM)              │
│  • Task Model                                       │
│  • Serializers (Validation)                         │
│  • Database Query Abstractions                      │
└─────────────────┬───────────────────────────────────┘
                  │
                  ▼
┌─────────────────────────────────────────────────────┐
│         Persistence Layer (SQLite)                  │
│  • tasks_task table                                 │
│  • auth_user table (Django)                         │
│  • Indexes for performance                          │
└─────────────────────────────────────────────────────┘
```

## Separation of Concerns

### 1. Presentation Layer (React Components)

Responsibility: User interface only
Files: `frontend/src/pages/`, `frontend/src/components/`

Components:

- `LoginPage` - Authentication UI
- `TaskPage` - Main application layout
- `TaskForm` - Task creation form
- `TaskList` - Task display with grouping
- `TaskItem` - Individual task card
- `CommandInterface` - Command input interface

Does NOT contain:

- State transition logic
- Business rules
- AI logic
- Database access

### 2. API Layer (Django REST)

Responsibility: HTTP request handling and routing
Files: `backend/tasks/views.py`, `backend/tasks/serializers.py`

Components:

- `TaskViewSet` - CRUD REST endpoints
- `AICommandView` - Natural language command endpoint
- Request validation via serializers

Does NOT contain:

- State transition logic (delegates to TaskStateMachine)
- AI parsing (delegates to AICommandProcessor)
- Direct business logic (only routing)

### 3. Business Logic Layer

#### TaskStateMachine (Core)

Responsibility: ALL state transition logic
File: `backend/tasks/state_machine.py` (70 lines)

```python
class TaskStateMachine:
    """Centralized state management"""

    VALID_TRANSITIONS = {
        "Not Started": ["In Progress"],
        "In Progress": ["Completed"],
        "Completed": []
    }

    @staticmethod
    def is_valid_transition(current_state, new_state):
        """Check if transition is allowed"""

    @staticmethod
    def transition(task, new_state):
        """Safely transition task state"""

    @staticmethod
    def get_valid_next_states(current_state):
        """Get possible next states"""
```

Key Points:

- NO imports from views, models, or command modules
- Pure business logic
- Can be tested independently
- Single source of truth for state rules
- Used by both UI (via views) and commands (via ai_service)

#### CommandProcessor (Untrusted Input)

Responsibility: Route natural language commands to business logic
File: `backend/tasks/ai_service.py` (250 lines)

```python
class AICommandProcessor:
    """Process commands through business logic"""

    def execute_command(self, user_input):
        # 1. Parse intent (untrusted)
        parsed = AIIntentParser.parse(user_input)

        # 2. Validate input
        # 3. Route to business logic
        # 4. Use same TaskStateMachine as UI
        # 5. Return result
```

Key Points:

- All outputs from parser are validated
- Calls same business logic as UI
- Handles ambiguous commands gracefully
- Cannot bypass state machine

#### IntentParser (Untrusted Input)

Responsibility: Parse natural language commands to structured intents
File: `backend/tasks/intent_parser.py` (200 lines)

```python
class AIIntentParser:
    """Parse natural language commands"""

    @staticmethod
    def parse(user_input):
        # Regex patterns for:
        # - Create task
        # - Start task
        # - Complete task
        # - List tasks
        # - Delete task
        # Returns structured intent dict
```

Key Points:

- Simple regex-based (deterministic)
- No external dependencies
- Transparent logic
- Marked as untrusted (output validated)
- Easy to replace with real NLP

### 4. Data Access Layer

Responsibility: Database abstraction via ORM
Files: `backend/tasks/models.py`, `backend/tasks/serializers.py`

Models:

```python
class Task(models.Model):
    user = ForeignKey(User)
    title = CharField(max_length=255)
    description = TextField(blank=True)
    state = CharField(choices=TaskState.CHOICES)
    created_at = DateTimeField(auto_now_add=True)
    updated_at = DateTimeField(auto_now=True)
```

Serializers:

```python
class TaskSerializer(ModelSerializer):
    # Input validation
    # Output formatting
    # State validation

class TaskStateTransitionSerializer(ModelSerializer):
    # Validate state transitions
    # Call TaskStateMachine for validation
    # Update task safely
```

### 5. Persistence Layer

Responsibility: Data storage and retrieval
Database: SQLite (db.sqlite3)

Schema:

- `tasks_task` table with state validation
- Foreign key to `auth_user` for user isolation
- Indexes on frequently queried columns

## Data Flow Examples

### Example 1: Create Task via UI

```
User Input: Click "Add Task" button with title "Prepare presentation"
     ↓
Frontend (TaskForm.js):
  - Validate input length
  - API call: POST /api/tasks/
     ↓
Backend (TaskViewSet.create):
  - Deserialize input (TaskSerializer)
  - Create Task with state="Not Started"
  - Save to database
     ↓
Response to Frontend:
  {id: 1, title: "Prepare presentation", state: "Not Started"}
     ↓
Frontend (TaskPage.js):
  - Update local state
  - Re-render task list
  - Show in "Not Started" section
```

### Example 2: Update State via UI

```
User Input: Click "Move to Completed" button on task
     ↓
Frontend (TaskItem.js):
  - API call: POST /api/tasks/1/complete/
     ↓
Backend (TaskViewSet.complete):
  - Get task from database
  - Call TaskStateMachine.transition(task, "Completed")
    - Validates: "In Progress" → "Completed" ✓
  - task.save()
     ↓
Response to Frontend:
  {id: 1, title: "Prepare presentation", state: "Completed", valid_next_states: []}
     ↓
Frontend (TaskPage.js):
  - Task moves to "Completed" section
```

### Example 3: AI Command Execution

```
User Input: Type "start working on presentation" in AI chat
     ↓
Frontend (AIAssistant.js):
  - API call: POST /api/ai/command/
  - Payload: {command: "start working on presentation"}
     ↓
Backend (AICommandView.post):
  - Create AICommandProcessor(request.user)
  - Call processor.execute_command("start working on presentation")
     ↓
AICommandProcessor._handle_update_state:
  - IntentParser.parse("start...") → returns structured intent
  - Validate task_reference: "presentation"
  - Query: Task.objects.filter(title__icontains="presentation")
  - Check: Exactly one match found ✓
  - Validate state transition:
    - Current: "Not Started"
    - New: "In Progress"
    - TaskStateMachine.is_valid_transition() → True ✓
  - Execute: TaskStateMachine.transition(task, "In Progress")
  - Save task
     ↓
Response to Frontend:
  {
    success: true,
    message: "✓ Updated 'Prepare presentation' to In Progress",
    task: {id: 1, title: "Prepare presentation", state: "In Progress"}
  }
     ↓
Frontend (AIAssistant.js):
  - Show response in chat
  - Call onCommandExecuted() → refresh task list
  - Task appears in "In Progress" section
```

### Example 4: Invalid State Transition

```
User Input: Task in "Completed" state, try to move to "In Progress"
     ↓
Frontend/AI: Request state transition
     ↓
Backend (TaskViewSet.transition_state or AICommandProcessor):
  - TaskStateMachine.is_valid_transition("Completed", "In Progress")
    - Look up: VALID_TRANSITIONS["Completed"] = []
    - "In Progress" not in [] → False
    - Return error message
     ↓
Response to Frontend:
  {
    error: "Cannot transition from 'Completed' to 'In Progress'. "
  }
     ↓
Frontend:
  - Display error to user
  - Do NOT update state locally
  - Task remains in "Completed"
```

## Testing Strategy

### Unit Tests (State Machine)

Located in: `backend/tasks/tests.py`

Tests for:

- Valid transitions pass
- Invalid transitions fail
- Each state's allowed transitions
- Error messages

Run with:

```bash
python manage.py test tasks
```

### Integration Tests (API)

Test scenarios:

- Create task → Verify in database
- Update state → Verify transition through state machine
- AI command → Verify calls same business logic as UI
- Invalid command → Verify error handling

### Manual Testing

See QUICK_START.md for walkthrough scenarios

## Design Patterns Used

### 1. State Machine Pattern

Centralized state management with valid transitions defined upfront.
**Why**: Ensures state consistency across all interfaces (UI, API, AI)

### 2. Layered Architecture

Separation of concerns into distinct layers.
**Why**: Easy to understand, modify, test independently

### 3. Adapter Pattern (AI Layer)

AI acts as adapter that converts natural language to business logic calls.
**Why**: Can replace AI implementation without changing business logic

### 4. Validator Pattern (Serializers)

Validation separate from models.
**Why**: Same validation used for UI and API requests

## Security Considerations

### 1. User Isolation

- Tasks filtered by `request.user`
- No cross-user task access
- Enforced at model query level

### 2. Input Validation

- Serializers validate all API inputs
- TaskStateMachine validates state transitions
- Length checks, type checks, format checks

### 3. Authentication

- Basic Auth (suitable for demo)
- Would use JWT/OAuth in production
- Per-user access control

### 4. Untrusted AI Layer

- AI output validated before execution
- Same business logic as UI
- Cannot bypass state machine

## Scalability Considerations

### Current Design (Good for)

- Single user development
- Small team collaboration (< 10 concurrent users)
- Single machine deployment

### To Scale:

1. **Database**: Migrate from SQLite to PostgreSQL
2. **API**: Use Gunicorn/uWSGI with multiple workers
3. **Frontend**: Build and deploy to CDN
4. **Authentication**: Implement JWT or OAuth2
5. **Caching**: Add Redis for session storage
6. **API Rate Limiting**: Prevent AI command abuse
7. **Monitoring**: Add logging, error tracking

## Future Enhancements

### High Priority

- Gemini API integration (real NLP)
- Task priorities
- Due dates and reminders

### Medium Priority

- Task categories/projects
- Subtasks
- Task comments
- File attachments

### Low Priority

- Dark mode
- Mobile app
- Offline support
- Advanced search

## Key Takeaways

1. **State Machine as Core**: All state logic in ONE place
2. **AI as Untrusted Input**: Validates and routes to business logic
3. **Clear Separation**: Each layer has ONE responsibility
4. **Same Logic Everywhere**: UI and AI use identical business logic
5. **Easy to Test**: Components can be tested independently
6. **Easy to Modify**: Change business rules in one place
7. **Easy to Replace**: Swap AI parser without touching other code

This design prioritizes **clarity** and **correctness** over feature complexity.
