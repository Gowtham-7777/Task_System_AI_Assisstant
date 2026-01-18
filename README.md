# Task Management System

A full-stack task management application with natural language command processing. The system emphasizes **separation of concerns**, **centralized business logic**, and **architecture clarity**.

## 🎯 Objective

Build a task management application where:

- Users can manage tasks through both UI and AI natural language commands
- State transitions follow strict rules enforced in one central location
- AI acts only as an input layer, not containing business logic
- The system remains fully functional even if AI is disabled

## 📋 Core Features

✅ **Task Management**

- Create tasks (initial state: "Not Started")
- View all tasks or filter by state
- Update task state following strict transitions
- Delete tasks

✅ **Task States**

- **Not Started** → **In Progress** → **Completed** (terminal state)
- Invalid transitions rejected gracefully
- All state logic in centralized state machine

✅ **Command Processing**

- Natural language command processing for task operations
- Robust error handling for invalid commands
- Example commands:
  - "Add task to prepare presentation"
  - "Start working on presentation task"
  - "Mark presentation task as completed"
  - "Show all completed tasks"

✅ **Responsive UI**

- Works on desktop, tablet, and mobile
- Real-time task updates
- Organized task display by state

## 🏗️ Architecture

### System Design

```
┌─────────────────────────────────────────────────────────────────┐
│                      REACT FRONTEND (UI Layer)                   │
│  • User interaction (create, update, delete tasks)              │
│  • Task display and filtering                                    │
│  • AI command input                                              │
└─────────────────────┬──────────────────────────────────────────┘
                      │
                      │ REST API (HTTP)
                      ▼
┌─────────────────────────────────────────────────────────────────┐
│                    DJANGO REST API (Service Layer)              │
├──────────────────────────────────────────────────────────────────┤
│                                                                   │
│  ┌────────────────────┐         ┌────────────────────────────┐  │
│  │   TaskViewSet      │         │  AICommandView             │  │
│  │ (CRUD endpoints)   │         │  (Natural Language Input)  │  │
│  └────────────────────┘         └────────────────────────────┘  │
│           │                              │                      │
│           ▼                              ▼                      │
│  ┌────────────────────┐         ┌────────────────────────────┐  │
│  │ Business Logic     │         │ AICommandProcessor         │  │
│  │ (Direct DB ops)    │         │ (Untrusted input layer)    │  │
│  └────────────────────┘         └────────────────────────────┘  │
│           │                              │                      │
│           └──────────────────┬───────────┘                      │
│                              ▼                                   │
│                   ┌────────────────────────────┐                │
│                   │   TaskStateMachine         │                │
│                   │ (CENTRALIZED STATE LOGIC)  │                │
│                   │ • Validates transitions    │                │
│                   │ • Enforces business rules  │                │
│                   │ • No UI or AI logic here   │                │
│                   └────────────────────────────┘                │
│                              │                                   │
│           ┌──────────────────┴──────────────────┐               │
│           ▼                                     ▼               │
│  ┌────────────────────┐         ┌────────────────────────────┐  │
│  │   Task Model       │         │   IntentParser             │  │
│  │ (SQLite via ORM)   │         │   (Regex-based NLP)        │  │
│  └────────────────────┘         │   (AI understanding)       │  │
│                                 └────────────────────────────┘  │
│                                                                   │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
                    ┌──────────────────┐
                    │  SQLite Database │
                    │   (db.sqlite3)   │
                    └──────────────────┘
```

### Key Architectural Principles

1. **Separation of Concerns**
   - Frontend: Only UI logic
   - API layer: Request handling and routing
   - Business logic: State transitions and task operations
   - AI layer: Intent parsing (untrusted)
   - Database: Persistence

2. **Centralized State Machine**
   - All state transitions go through `TaskStateMachine`
   - Located in `backend/tasks/state_machine.py`
   - No UI or AI code contains state logic
   - Valid transitions defined in one place

3. **Untrusted AI Layer**
   - AI output is validated before execution
   - AI calls the same business logic as UI
   - If AI is removed, system works unchanged
   - All validation happens in views and business logic

## 📁 Project Structure

```
.
├── backend/                          # Django application
│   ├── manage.py                     # Django management script
│   ├── requirements.txt              # Python dependencies
│   ├── .env.example                  # Environment variables template
│   ├── config/                       # Django settings
│   │   ├── settings.py               # Configuration
│   │   ├── urls.py                   # URL routing
│   │   └── wsgi.py                   # WSGI application
│   └── tasks/                        # Task management app
│       ├── models.py                 # Task model
│       ├── views.py                  # API endpoints
│       ├── serializers.py            # DRF serializers
│       ├── admin.py                  # Django admin
│       ├── state_machine.py          # ⭐ CENTRALIZED STATE LOGIC
│       ├── intent_parser.py          # ⭐ INTENT PARSING (Untrusted)
│       ├── ai_service.py             # ⭐ AI COMMAND PROCESSOR
│       └── apps.py
│
├── frontend/                         # React application
│   ├── package.json                  # Dependencies
│   ├── public/
│   │   └── index.html                # HTML entry point
│   └── src/
│       ├── App.js                    # Root component
│       ├── api.js                    # API client
│       ├── pages/
│       │   ├── LoginPage.js          # Authentication
│       │   ├── LoginPage.css
│       │   ├── TaskPage.js           # Main task interface
│       │   └── TaskPage.css
│       └── components/
│           ├── TaskForm.js           # Task creation
│           ├── TaskForm.css
│           ├── TaskList.js           # Task display
│           ├── TaskList.css
│           ├── TaskItem.js           # Individual task
│           ├── TaskItem.css
│           ├── AIAssistant.js        # AI chat interface
│           └── AIAssistant.css
│
└── README.md                         # This file
```

## 🗄️ Database Design

### Technology: SQLite

**Why SQLite?**

- ✅ No external server required
- ✅ Suitable for development and small deployments
- ✅ Django ORM handles all database operations
- ✅ Easy to backup (single file)
- ✅ Sufficient for this use case

### Schema

#### Task Table

```sql
CREATE TABLE tasks_task (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    title VARCHAR(255) NOT NULL,
    description TEXT,
    state VARCHAR(20) NOT NULL DEFAULT 'Not Started',
    created_at DATETIME AUTO_NOW_ADD,
    updated_at DATETIME AUTO_NOW,
    FOREIGN KEY (user_id) REFERENCES auth_user(id),
    CONSTRAINT valid_state CHECK (
        state IN ('Not Started', 'In Progress', 'Completed')
    )
);

CREATE INDEX idx_user_state ON tasks_task(user_id, state);
CREATE INDEX idx_user_created ON tasks_task(user_id, created_at DESC);
```

### Data Integrity

- Foreign key constraint to `auth_user`
- Check constraint on `state` field
- Indexes on frequently queried columns
- Timestamps for audit trail

## 🔄 State Transition Design

### Valid Transitions

```
┌──────────────┐
│ Not Started  │ ← Initial state (all new tasks)
└──────┬───────┘
       │ (can transition to)
       ▼
┌──────────────┐
│ In Progress  │
└──────┬───────┘
       │ (can transition to)
       ▼
┌──────────────┐
│ Completed    │ ← Terminal state (no transitions out)
└──────────────┘
```

### Implementation

**File:** `backend/tasks/state_machine.py`

```python
class TaskStateMachine:
    VALID_TRANSITIONS = {
        TaskState.NOT_STARTED: [TaskState.IN_PROGRESS],
        TaskState.IN_PROGRESS: [TaskState.COMPLETED],
        TaskState.COMPLETED: [],  # Terminal
    }

    @staticmethod
    def is_valid_transition(current_state, new_state):
        # Returns (is_valid: bool, error_message: str)
        ...

    @staticmethod
    def transition(task, new_state):
        # Safely transitions task or raises ValueError
        ...
```

### Validation Rules

1. ✅ Task created in "Not Started" state
2. ✅ Can move "Not Started" → "In Progress"
3. ✅ Can move "In Progress" → "Completed"
4. ❌ Cannot skip states (e.g., "Not Started" → "Completed")
5. ❌ Cannot move backwards (e.g., "Completed" → "In Progress")
6. ❌ Cannot move out of "Completed"

### Error Handling

Invalid transitions rejected with clear messages:

```json
{
  "error": "Cannot transition from 'Completed' to 'In Progress'. "
}
```

## 🤖 AI Integration

### Architecture: "AI as Untrusted Input Layer"

The AI component is designed as an untrusted input interpreter that:

1. Parses natural language to structured intent
2. Validates all outputs
3. Calls the same business logic as the UI
4. Cannot bypass any validation

### AI Processing Pipeline

```
User Input (Natural Language)
        │
        ▼
┌──────────────────────────────────────┐
│ IntentParser (intent_parser.py)      │ ← Untrusted
│ • Regex-based NLP                    │
│ • Extracts intent and parameters     │
│ • Returns structured action          │
└──────┬───────────────────────────────┘
       │
       ▼
┌──────────────────────────────────────┐
│ Validation Layer (in AICommandProcessor)
│ • Check action type                  │
│ • Validate parameters                │
│ • Check for ambiguous task names     │
└──────┬───────────────────────────────┘
       │
       ▼
┌──────────────────────────────────────┐
│ Business Logic (same as UI)          │
│ • Task creation                      │
│ • State transitions (via TaskStateMachine)
│ • Task deletion                      │
│ • Task queries                       │
└──────┬───────────────────────────────┘
       │
       ▼
┌──────────────────────────────────────┐
│ Database Operations (ORM)            │
└──────────────────────────────────────┘
```

### Intent Parser

**File:** `backend/tasks/intent_parser.py`

Recognizes and parses:

| Command Intent | Example                            | Parsed As                                                                    |
| -------------- | ---------------------------------- | ---------------------------------------------------------------------------- |
| Create Task    | "Add task to prepare presentation" | `{action: CREATE_TASK, title: "prepare presentation"}`                       |
| Start Task     | "Start working on presentation"    | `{action: UPDATE_STATE, task_ref: "presentation", new_state: "In Progress"}` |
| Complete Task  | "Mark presentation as completed"   | `{action: UPDATE_STATE, task_ref: "presentation", new_state: "Completed"}`   |
| List Tasks     | "Show all completed tasks"         | `{action: LIST_TASKS, filter_state: "Completed"}`                            |
| Delete Task    | "Delete the presentation task"     | `{action: DELETE_TASK, task_ref: "presentation"}`                            |

### AI Command Processor

**File:** `backend/tasks/ai_service.py`

Routes parsed intents to business logic:

1. **Validates** all inputs (length, type, format)
2. **Handles ambiguity** gracefully:
   - No matching tasks: "No task found matching 'presentation'"
   - Multiple matches: "Multiple tasks match 'presentation'. Be more specific."
   - Non-existent task: Clear error message
3. **Executes** through the same business logic as UI
4. **Returns** structured response with status and result

### Example: "Start working on presentation task"

```
INPUT: "start working on presentation task"
  ↓
PARSING:
  action: UPDATE_STATE
  task_reference: "presentation task"
  new_state: "In Progress"
  ↓
VALIDATION:
  ✓ Task reference not empty
  ✓ New state is valid
  ✓ Search: Task.objects.filter(title__icontains="presentation task")
  ✓ Found exactly one match: "Prepare presentation"
  ✓ Current state is "Not Started"
  ✓ Transition "Not Started" → "In Progress" is valid
  ↓
EXECUTION:
  TaskStateMachine.transition(task, "In Progress")
  task.save()
  ↓
RESPONSE:
  {
    "success": true,
    "message": "✓ Updated 'Prepare presentation' to In Progress",
    "task": {id: 1, title: "Prepare presentation", state: "In Progress"}
  }
```

### Ambiguity Handling

```python
# If multiple tasks match:
Task 1: "Prepare presentation slides"
Task 2: "Prepare presentation notes"

INPUT: "start presentation"

RESPONSE:
{
  "success": false,
  "message": 'Multiple tasks match "presentation":
              "Prepare presentation slides", "Prepare presentation notes".
              Be more specific.'
}
```

### What AI CANNOT Do

❌ Directly modify database  
❌ Create invalid state transitions  
❌ Bypass validation  
❌ Skip permission checks  
❌ Contain business rules

### Why This Design?

1. **Security**: Untrusted input layer
2. **Maintainability**: All business logic in one place
3. **Testability**: Same logic tested for UI and AI
4. **Flexibility**: Can replace AI with different NLP engine
5. **Reliability**: System works if AI disabled

## 🔐 Authentication & Authorization

### Implementation

- **Type**: Basic HTTP Authentication
- **Provider**: Django REST Framework's `BasicAuthentication`
- **Scope**: Per-user task isolation

### How It Works

```
User inputs: username + password
  ↓
Stored in localStorage (for demo)
  ↓
Sent with every API request (Authorization header)
  ↓
Django authenticates user
  ↓
Tasks filtered to current user only: Task.objects.filter(user=request.user)
```

### Demo Users

Create any credentials during login. Django creates user automatically.

```bash
# Example via Django shell:
$ python manage.py shell
>>> from django.contrib.auth.models import User
>>> User.objects.create_user('demo', 'demo@test.com', 'demo')
```

## 🚀 Installation & Setup

### Prerequisites

- Python 3.9+
- Node.js 14+
- pip
- npm or yarn

### Backend Setup

```bash
# Navigate to backend
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Create .env file (copy from .env.example)
cp .env.example .env

# Apply migrations
python manage.py migrate

# Create superuser (optional, for admin panel)
python manage.py createsuperuser

# Run development server
python manage.py runserver
```

The backend will be available at `http://localhost:8000/api/`

### Frontend Setup

```bash
# Navigate to frontend
cd frontend

# Install dependencies
npm install

# Start development server
npm start
```

The frontend will open at `http://localhost:3000/`

### Quick Start

```bash
# Terminal 1 - Backend
cd backend
source venv/bin/activate  # or venv\Scripts\activate on Windows
python manage.py runserver

# Terminal 2 - Frontend
cd frontend
npm start
```

## 📝 API Endpoints

### Task Management

| Method | Endpoint                                   | Description                             |
| ------ | ------------------------------------------ | --------------------------------------- |
| GET    | `/api/tasks/`                              | List all tasks                          |
| POST   | `/api/tasks/`                              | Create task                             |
| GET    | `/api/tasks/{id}/`                         | Get task details                        |
| PATCH  | `/api/tasks/{id}/`                         | Update task                             |
| DELETE | `/api/tasks/{id}/`                         | Delete task                             |
| GET    | `/api/tasks/by_state/?state=In%20Progress` | Filter by state                         |
| POST   | `/api/tasks/{id}/start/`                   | Start task (Not Started → In Progress)  |
| POST   | `/api/tasks/{id}/complete/`                | Complete task (In Progress → Completed) |
| POST   | `/api/tasks/{id}/transition_state/`        | Custom state transition                 |

### AI Commands

| Method | Endpoint           | Description                      |
| ------ | ------------------ | -------------------------------- |
| POST   | `/api/ai/command/` | Execute natural language command |

**Request:**

```json
{
  "command": "Add task to prepare presentation"
}
```

**Response (Success):**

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

**Response (Error):**

```json
{
  "success": false,
  "message": "Could not understand that command. Try commands like..."
}
```

## 🧪 Testing the System

### Test Scenario 1: Create & Progress Task

```bash
# Create task via UI
Click "Add Task" → Enter "Prepare presentation" → Click "Add Task"

# Start task via AI
Type in AI: "start working on presentation"
AI Response: "✓ Updated 'Prepare presentation' to In Progress"

# Complete task via UI
Click "Move to Completed" button

# Verify
See "Completed (1)" group
```

### Test Scenario 2: Ambiguous Command Handling

```bash
# Create two similar tasks via UI
1. "Prepare presentation slides"
2. "Prepare presentation notes"

# Try ambiguous command
Type in AI: "start preparation"
AI Response: 'Multiple tasks match "preparation":
              "Prepare presentation slides", "Prepare presentation notes".
              Be more specific.'

# Use specific command
Type in AI: "start slides"
AI Response: "✓ Updated 'Prepare presentation slides' to In Progress"
```

### Test Scenario 3: Invalid State Transition

```bash
# Try invalid transition
Create task → Complete it (2 steps) → Try to go back to "In Progress"

Response: "Cannot transition from 'Completed' to 'In Progress'. "
```

### Test Scenario 4: AI Commands

```bash
# Create tasks
"add task to write documentation"
"add task to review code"
"add task to deploy application"

# List all
"show all tasks"

# Filter by state
"show all completed tasks"

# Start task
"start working on code review"

# Complete task
"mark deployment as completed"

# Delete task
"delete documentation task"
```

## 📊 Code Quality & Design

### Separation of Concerns

```
✓ UI Logic: React components (pages/, components/)
✓ API Layer: Django views (views.py)
✓ Business Logic: State machine + validators (state_machine.py)
✓ AI Layer: Intent parser + command processor (intent_parser.py, ai_service.py)
✓ Data Layer: Models & ORM (models.py)
✓ Database: SQLite via Django ORM (settings.py)
```

### Key Design Files

1. **`backend/tasks/state_machine.py`** - ⭐ Core business logic
   - All state transitions centralized
   - No UI or AI knowledge
   - Easy to test and modify

2. **`backend/tasks/intent_parser.py`** - AI Intent Recognition
   - Regex-based NLP (no machine learning)
   - Simple, maintainable, testable
   - Returns structured intent objects

3. **`backend/tasks/ai_service.py`** - AI Command Execution
   - Routes intents to business logic
   - Validates all inputs
   - Handles ambiguity and errors

4. **`backend/tasks/views.py`** - API Endpoints
   - RESTful CRUD operations
   - AI command endpoint
   - User isolation

5. **`frontend/src/api.js`** - Frontend API Client
   - Centralized API communication
   - Axios configuration
   - Error handling

## 🔄 Trade-offs & Decisions

### 1. Simple Regex-based NLP vs. Machine Learning

**Decision**: Regex-based intent parser

**Why?**

- ✅ Easy to understand and maintain
- ✅ Deterministic behavior
- ✅ No external ML service required
- ✅ Fast and lightweight
- ❌ Limited to predefined patterns
- ❌ Doesn't learn from usage

**When to upgrade**: If natural language understanding becomes critical, replace with Gemini API integration.

### 2. Basic Auth vs. JWT/OAuth

**Decision**: Basic HTTP Authentication

**Why?**

- ✅ Simple for development/demo
- ✅ Django built-in support
- ✅ Sufficient for single-user scenario
- ❌ Not secure in production without HTTPS
- ❌ No refresh tokens

**Production**: Use Django-rest-framework's token auth or JWT.

### 3. SQLite vs. MongoDB

**Decision**: SQLite

**Why?**

- ✅ No server setup required
- ✅ Single file, easy backup
- ✅ Django ORM works seamlessly
- ✅ Sufficient for this task
- ❌ Limited concurrent writes
- ❌ Not ideal for distributed systems

**Scaling**: Use PostgreSQL for production.

### 4. Centralized State Machine vs. Model Methods

**Decision**: Centralized state machine class

**Why?**

- ✅ Single source of truth
- ✅ Easy to test independently
- ✅ Can be reused in UI, API, AI
- ✅ No scattered business logic
- ❌ Slightly more code

**Benefit**: Any component (UI, API, AI) can safely transition states knowing the logic is identical.

## 📈 Possible Enhancements

1. **Gemini API Integration**: Replace regex parser with actual Gemini API
2. **Task Priorities**: Add priority levels (Low, Medium, High)
3. **Task Categories**: Organize tasks into projects
4. **Due Dates**: Add deadline and reminder functionality
5. **Subtasks**: Break tasks into smaller steps
6. **Comments**: Collaborative task discussions
7. **File Attachments**: Attach files to tasks
8. **Advanced Filtering**: Search, sort, advanced filters
9. **Data Export**: Export tasks to CSV/PDF
10. **Dark Mode**: UI theme toggle

## 🐛 Troubleshooting

### Frontend won't connect to backend

**Problem**: CORS error or 404

**Solution:**

1. Ensure backend runs on `http://localhost:8000`
2. Check `CORS_ALLOWED_ORIGINS` in `backend/config/settings.py`
3. Verify API endpoints in `frontend/src/api.js`

### Database locked error

**Problem**: "database is locked"

**Solution:**

1. Close all Django processes
2. Delete `db.sqlite3` and recreate: `python manage.py migrate`
3. Ensure only one runserver instance

### Authentication issues

**Problem**: 401 Unauthorized on API calls

**Solution:**

1. Verify user credentials are correct
2. Check localStorage has `auth_token`
3. Ensure basic auth headers are sent with requests

## 📚 Project Files Summary

| File               | Purpose           | Key Code                                 |
| ------------------ | ----------------- | ---------------------------------------- |
| `state_machine.py` | State transitions | `TaskStateMachine.is_valid_transition()` |
| `intent_parser.py` | NLP parsing       | `AIIntentParser.parse()`                 |
| `ai_service.py`    | AI execution      | `AICommandProcessor.execute_command()`   |
| `models.py`        | Data model        | `Task` model                             |
| `views.py`         | API endpoints     | `TaskViewSet`, `AICommandView`           |
| `App.js`           | React root        | Main component                           |
| `TaskPage.js`      | Main interface    | Task management UI                       |
| `AIAssistant.js`   | AI chat           | Message handling                         |

## 🎓 Learning Resources

### Concepts Demonstrated

- **Clean Architecture**: Separation of concerns
- **State Machines**: Formal state management
- **Untrusted Input**: Validation and sanitization
- **API Design**: RESTful principles
- **React**: Hooks, state management
- **Django**: ORM, serializers, viewsets
- **Database Design**: Schema, indexes, constraints

### Files to Study

1. Start with `state_machine.py` - Core business logic
2. Then `ai_service.py` - How intent maps to business logic
3. Then `views.py` - API layer
4. Then React components - UI layer

## 📄 License & Credits

This project is for evaluation purposes as part of the Software Developer Selection Task.

---

**Built with**: Django, Django REST Framework, React, SQLite

**Time to Build**: ~4 hours

**Architecture Focus**: Clarity, separation of concerns, correctness
