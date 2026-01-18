"""
Task state machine - Centralized state transition logic
This module contains ALL state transition rules and must be the ONLY place
where state transitions are validated and executed.
"""

class TaskState:
    """Valid task states"""
    NOT_STARTED = "Not Started"
    IN_PROGRESS = "In Progress"
    COMPLETED = "Completed"
    
    CHOICES = [
        (NOT_STARTED, NOT_STARTED),
        (IN_PROGRESS, IN_PROGRESS),
        (COMPLETED, COMPLETED),
    ]
    
    ALL_STATES = [NOT_STARTED, IN_PROGRESS, COMPLETED]


class TaskStateMachine:
    """
    Centralized state machine for task transitions.
    This is the ONLY place where state transition logic exists.
    All state changes MUST go through this class.
    """
    
    # Define valid transitions
    VALID_TRANSITIONS = {
        TaskState.NOT_STARTED: [TaskState.IN_PROGRESS],
        TaskState.IN_PROGRESS: [TaskState.COMPLETED],
        TaskState.COMPLETED: [],  # Terminal state
    }
    
    @staticmethod
    def is_valid_transition(current_state, new_state):
        """
        Check if a transition is valid.
        Returns (is_valid, error_message)
        """
        if current_state not in TaskStateMachine.VALID_TRANSITIONS:
            return False, f"Unknown current state: {current_state}"
        
        if new_state not in TaskState.ALL_STATES:
            return False, f"Unknown target state: {new_state}"
        
        allowed_transitions = TaskStateMachine.VALID_TRANSITIONS[current_state]
        
        if new_state not in allowed_transitions:
            return False, f"Cannot transition from '{current_state}' to '{new_state}'. "
        
        return True, None
    
    @staticmethod
    def transition(task, new_state):
        """
        Safely transition a task to a new state.
        Raises ValueError if transition is invalid.
        """
        current_state = task.state
        is_valid, error_message = TaskStateMachine.is_valid_transition(current_state, new_state)
        
        if not is_valid:
            raise ValueError(error_message)
        
        task.state = new_state
        return task
    
    @staticmethod
    def get_valid_next_states(current_state):
        """Get all valid next states from the current state"""
        return TaskStateMachine.VALID_TRANSITIONS.get(current_state, [])
