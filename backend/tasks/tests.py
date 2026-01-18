"""
Unit tests for Task State Machine
Tests the core business logic that validates all state transitions
"""
import unittest
from tasks.state_machine import TaskState, TaskStateMachine


class TestTaskState(unittest.TestCase):
    """Test TaskState constants"""
    
    def test_state_constants(self):
        self.assertEqual(TaskState.NOT_STARTED, "Not Started")
        self.assertEqual(TaskState.IN_PROGRESS, "In Progress")
        self.assertEqual(TaskState.COMPLETED, "Completed")
    
    def test_state_choices(self):
        self.assertEqual(len(TaskState.CHOICES), 3)


class TestTaskStateMachine(unittest.TestCase):
    """Test state transition logic"""
    
    def test_valid_transition_not_started_to_in_progress(self):
        """Can transition from Not Started to In Progress"""
        is_valid, error = TaskStateMachine.is_valid_transition(
            TaskState.NOT_STARTED,
            TaskState.IN_PROGRESS
        )
        self.assertTrue(is_valid)
        self.assertIsNone(error)
    
    def test_valid_transition_in_progress_to_completed(self):
        """Can transition from In Progress to Completed"""
        is_valid, error = TaskStateMachine.is_valid_transition(
            TaskState.IN_PROGRESS,
            TaskState.COMPLETED
        )
        self.assertTrue(is_valid)
        self.assertIsNone(error)
    
    def test_invalid_transition_not_started_to_completed(self):
        """Cannot skip directly from Not Started to Completed"""
        is_valid, error = TaskStateMachine.is_valid_transition(
            TaskState.NOT_STARTED,
            TaskState.COMPLETED
        )
        self.assertFalse(is_valid)
        self.assertIsNotNone(error)
    
    def test_invalid_transition_backwards(self):
        """Cannot transition backwards"""
        is_valid, error = TaskStateMachine.is_valid_transition(
            TaskState.COMPLETED,
            TaskState.IN_PROGRESS
        )
        self.assertFalse(is_valid)
        self.assertIsNotNone(error)
    
    def test_invalid_transition_from_completed(self):
        """Cannot transition out of Completed state"""
        is_valid, error = TaskStateMachine.is_valid_transition(
            TaskState.COMPLETED,
            TaskState.NOT_STARTED
        )
        self.assertFalse(is_valid)
        self.assertIsNotNone(error)
    
    def test_get_valid_next_states(self):
        """Get valid next states for each state"""
        # Not Started can go to In Progress
        next_states = TaskStateMachine.get_valid_next_states(TaskState.NOT_STARTED)
        self.assertEqual(next_states, [TaskState.IN_PROGRESS])
        
        # In Progress can go to Completed
        next_states = TaskStateMachine.get_valid_next_states(TaskState.IN_PROGRESS)
        self.assertEqual(next_states, [TaskState.COMPLETED])
        
        # Completed has no next states
        next_states = TaskStateMachine.get_valid_next_states(TaskState.COMPLETED)
        self.assertEqual(next_states, [])


class TestIntentParser(unittest.TestCase):
    """Test natural language intent parsing"""
    
    def test_parse_create_task(self):
        from tasks.intent_parser import AIIntentParser, IntentAction
        
        result = AIIntentParser.parse("add task to prepare presentation")
        self.assertEqual(result['action'], IntentAction.CREATE_TASK)
        self.assertIn('presentation', result['title'].lower())
    
    def test_parse_start_task(self):
        from tasks.intent_parser import AIIntentParser, IntentAction
        
        result = AIIntentParser.parse("start working on presentation")
        self.assertEqual(result['action'], IntentAction.UPDATE_STATE)
        self.assertEqual(result['new_state'], 'In Progress')
    
    def test_parse_complete_task(self):
        from tasks.intent_parser import AIIntentParser, IntentAction
        
        result = AIIntentParser.parse("mark presentation as completed")
        self.assertEqual(result['action'], IntentAction.UPDATE_STATE)
        self.assertEqual(result['new_state'], 'Completed')
    
    def test_parse_list_tasks(self):
        from tasks.intent_parser import AIIntentParser, IntentAction
        
        result = AIIntentParser.parse("show all completed tasks")
        self.assertEqual(result['action'], IntentAction.LIST_TASKS)
        self.assertEqual(result['filter_state'], 'Completed')
    
    def test_parse_delete_task(self):
        from tasks.intent_parser import AIIntentParser, IntentAction
        
        result = AIIntentParser.parse("delete the presentation task")
        self.assertEqual(result['action'], IntentAction.DELETE_TASK)


if __name__ == '__main__':
    unittest.main()
