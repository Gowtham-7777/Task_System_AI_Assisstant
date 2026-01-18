"""
AI Service - Processes AI commands through business logic
AI acts as an untrusted input layer. All outputs are validated.
"""
from typing import Dict
from django.contrib.auth.models import User
from django.db.models import Q
from .models import Task
from .state_machine import TaskStateMachine, TaskState
from .intent_parser import AIIntentParser, IntentAction


class AICommandProcessor:
    """
    Process AI commands and route them to business logic.
    This layer is untrusted - all AI outputs are validated.
    """
    
    def __init__(self, user: User):
        self.user = user
    
    def execute_command(self, user_input: str) -> Dict:
        """
        Execute an AI command by:
        1. Parsing intent from natural language
        2. Validating the intent
        3. Routing to appropriate business logic
        """
        try:
            # Step 1: Parse intent (untrusted)
            parsed = AIIntentParser.parse(user_input)
            
            if parsed['action'] == IntentAction.UNKNOWN:
                return {
                    'success': False,
                    'message': 'I could not understand that command. Try commands like: "add task to prepare presentation", "start working on presentation", "show all completed tasks"'
                }
            
            # Step 2: Route to business logic with validation
            if parsed['action'] == IntentAction.CREATE_TASK:
                return self._handle_create_task(parsed)
            
            elif parsed['action'] == IntentAction.UPDATE_STATE:
                return self._handle_update_state(parsed)
            
            elif parsed['action'] == IntentAction.LIST_TASKS:
                return self._handle_list_tasks(parsed)
            
            elif parsed['action'] == IntentAction.DELETE_TASK:
                return self._handle_delete_task(parsed)
            
            else:
                return {
                    'success': False,
                    'message': 'Unknown action type'
                }
        
        except Exception as e:
            return {
                'success': False,
                'message': f'Error processing command: {str(e)}'
            }
    
    def _handle_create_task(self, parsed: Dict) -> Dict:
        """Create a task via business logic"""
        title = parsed.get('title', '').strip()
        
        # Validation
        if not title:
            return {'success': False, 'message': 'Task title cannot be empty'}
        
        if len(title) > 255:
            return {'success': False, 'message': 'Task title is too long (max 255 characters)'}
        
        # Business logic: Create task
        try:
            task = Task.objects.create(
                user=self.user,
                title=title,
                state=TaskState.NOT_STARTED
            )
            return {
                'success': True,
                'message': f'✓ Created task: "{task.title}"',
                'task': {
                    'id': task.id,
                    'title': task.title,
                    'state': task.state
                }
            }
        except Exception as e:
            return {'success': False, 'message': f'Failed to create task: {str(e)}'}
    
    def _handle_update_state(self, parsed: Dict) -> Dict:
        """Update task state via business logic"""
        task_reference = parsed.get('task_reference', '').strip()
        new_state = parsed.get('new_state')
        
        # Validation
        if not task_reference:
            return {'success': False, 'message': 'Task reference cannot be empty'}
        
        if new_state not in TaskState.ALL_STATES:
            return {'success': False, 'message': f'Invalid state: {new_state}'}
        
        # Find task (handle ambiguity)
        matching_tasks = Task.objects.filter(
            user=self.user,
            title__icontains=task_reference
        )
        
        if not matching_tasks.exists():
            return {
                'success': False,
                'message': f'No task found matching "{task_reference}". Try: "list all tasks"'
            }
        
        if matching_tasks.count() > 1:
            task_names = ', '.join([f'"{t.title}"' for t in matching_tasks])
            return {
                'success': False,
                'message': f'Multiple tasks match "{task_reference}": {task_names}. Be more specific.'
            }
        
        task = matching_tasks.first()
        
        # Validate state transition
        is_valid, error_message = TaskStateMachine.is_valid_transition(task.state, new_state)
        if not is_valid:
            return {'success': False, 'message': error_message}
        
        # Business logic: Update state using state machine
        try:
            TaskStateMachine.transition(task, new_state)
            task.save()
            return {
                'success': True,
                'message': f'✓ Updated "{task.title}" to {new_state}',
                'task': {
                    'id': task.id,
                    'title': task.title,
                    'state': task.state
                }
            }
        except Exception as e:
            return {'success': False, 'message': f'Failed to update task: {str(e)}'}
    
    def _handle_list_tasks(self, parsed: Dict) -> Dict:
        """List tasks with optional state filter"""
        filter_state = parsed.get('filter_state')
        
        # Business logic: Query tasks
        query = Task.objects.filter(user=self.user)
        
        if filter_state:
            query = query.filter(state=filter_state)
        
        tasks = list(query.values('id', 'title', 'state'))
        
        if not tasks:
            state_text = f' {filter_state}' if filter_state else ''
            return {
                'success': True,
                'message': f'No{state_text} tasks found.',
                'tasks': []
            }
        
        # Group by state for display
        grouped = {}
        for task in tasks:
            state = task['state']
            if state not in grouped:
                grouped[state] = []
            grouped[state].append(task)
        
        message_parts = []
        for state in [TaskState.NOT_STARTED, TaskState.IN_PROGRESS, TaskState.COMPLETED]:
            if state in grouped:
                count = len(grouped[state])
                message_parts.append(f'{count} {state}')
        
        message = f'Found {len(tasks)} task(s): {", ".join(message_parts)}'
        
        return {
            'success': True,
            'message': message,
            'tasks': tasks,
            'grouped_by_state': grouped
        }
    
    def _handle_delete_task(self, parsed: Dict) -> Dict:
        """Delete a task via business logic"""
        task_reference = parsed.get('task_reference', '').strip()
        
        # Validation
        if not task_reference:
            return {'success': False, 'message': 'Task reference cannot be empty'}
        
        # Find task
        matching_tasks = Task.objects.filter(
            user=self.user,
            title__icontains=task_reference
        )
        
        if not matching_tasks.exists():
            return {
                'success': False,
                'message': f'No task found matching "{task_reference}"'
            }
        
        if matching_tasks.count() > 1:
            task_names = ', '.join([f'"{t.title}"' for t in matching_tasks])
            return {
                'success': False,
                'message': f'Multiple tasks match "{task_reference}": {task_names}. Be more specific.'
            }
        
        task = matching_tasks.first()
        task_title = task.title
        
        # Business logic: Delete task
        try:
            task.delete()
            return {
                'success': True,
                'message': f'✓ Deleted task: "{task_title}"'
            }
        except Exception as e:
            return {'success': False, 'message': f'Failed to delete task: {str(e)}'}
