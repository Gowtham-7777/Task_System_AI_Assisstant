"""
AI Intent Parser - Converts natural language to structured actions
This module is UNTRUSTED - all outputs are validated before execution.
"""
import re
from typing import Dict, Optional, Tuple, List

class IntentAction:
    """Types of actions the AI can interpret"""
    CREATE_TASK = "create_task"
    UPDATE_STATE = "update_state"
    LIST_TASKS = "list_tasks"
    SHOW_TASK_STATE = "show_task_state"
    DELETE_TASK = "delete_task"
    UNKNOWN = "unknown"


class AIIntentParser:
    """
    Parse natural language commands into structured actions.
    This parser is intentionally simple and designed to be extended.
    """
    
    @staticmethod
    def parse(user_input: str) -> Dict:
        """
        Parse natural language input into a structured action.
        Returns a dictionary with 'action' and relevant parameters.
        All outputs must be validated before execution.
        """
        user_input = user_input.strip().lower()
        
        # CREATE TASK
        if re.search(r'(add|create|new).*task', user_input):
            return AIIntentParser._parse_create_task(user_input)
        
        # UPDATE STATE - Start working / In Progress
        elif re.search(r'(start|begin|work on|resume).*task', user_input):
            return AIIntentParser._parse_start_task(user_input)
        
        # UPDATE STATE - Complete / Mark done
        elif re.search(r'(complete|finish|done|mark.*complete|mark.*done)', user_input):
            return AIIntentParser._parse_complete_task(user_input)
        
        # LIST TASKS by state
        elif re.search(r'(show|list|display|view|get).*task', user_input):
            return AIIntentParser._parse_list_tasks(user_input)
        
        # DELETE TASK
        elif re.search(r'(delete|remove|drop).*task', user_input):
            return AIIntentParser._parse_delete_task(user_input)
        
        else:
            return {
                'action': IntentAction.UNKNOWN,
                'confidence': 0.0,
                'error': 'Could not understand the command'
            }
    
    @staticmethod
    def _parse_create_task(user_input: str) -> Dict:
        """Extract task title from creation commands"""
        # Patterns: "add task to do X", "create task X", "new task for Y"
        patterns = [
            r'(?:add|create|new)\s+task\s+(?:to|for|)?\s*(.+)',
            r'task\s*:?\s*(.+)',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, user_input)
            if match:
                title = match.group(1).strip()
                title = re.sub(r'\s+', ' ', title)  # Clean whitespace
                if title and len(title) > 0:
                    return {
                        'action': IntentAction.CREATE_TASK,
                        'title': title,
                        'confidence': 0.9
                    }
        
        return {
            'action': IntentAction.UNKNOWN,
            'confidence': 0.3,
            'error': 'Could not extract task title from create command'
        }
    
    @staticmethod
    def _parse_start_task(user_input: str) -> Dict:
        """Extract task reference and return start task action"""
        # Patterns: "start working on X", "begin task X", "resume X"
        patterns = [
            r'(?:start|begin|work on|resume|work on)\s+(?:task|the|my|)?\s*(.+)',
            r'start\s+(?:on\s+)?(.+)',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, user_input)
            if match:
                task_ref = match.group(1).strip()
                task_ref = re.sub(r'\s+', ' ', task_ref)
                if task_ref:
                    return {
                        'action': IntentAction.UPDATE_STATE,
                        'task_reference': task_ref,
                        'new_state': 'In Progress',
                        'confidence': 0.9
                    }
        
        return {
            'action': IntentAction.UNKNOWN,
            'confidence': 0.3,
            'error': 'Could not identify which task to start'
        }
    
    @staticmethod
    def _parse_complete_task(user_input: str) -> Dict:
        """Extract task reference and return complete task action"""
        patterns = [
            r'(?:complete|finish|mark.*as.*complete|mark.*done)\s+(?:task|the|my|)?\s*(.+)',
            r'(?:complete|finish)\s+(.+)',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, user_input)
            if match:
                task_ref = match.group(1).strip()
                task_ref = re.sub(r'\s+', ' ', task_ref)
                if task_ref:
                    return {
                        'action': IntentAction.UPDATE_STATE,
                        'task_reference': task_ref,
                        'new_state': 'Completed',
                        'confidence': 0.9
                    }
        
        return {
            'action': IntentAction.UNKNOWN,
            'confidence': 0.3,
            'error': 'Could not identify which task to complete'
        }
    
    @staticmethod
    def _parse_list_tasks(user_input: str) -> Dict:
        """Extract filter criteria for list tasks action"""
        filter_state = None
        
        if 'completed' in user_input:
            filter_state = 'Completed'
        elif 'in progress' in user_input or 'working' in user_input or 'in-progress' in user_input:
            filter_state = 'In Progress'
        elif 'not started' in user_input or 'todo' in user_input or 'pending' in user_input:
            filter_state = 'Not Started'
        
        return {
            'action': IntentAction.LIST_TASKS,
            'filter_state': filter_state,
            'confidence': 0.95
        }
    
    @staticmethod
    def _parse_delete_task(user_input: str) -> Dict:
        """Extract task reference and return delete task action"""
        patterns = [
            r'(?:delete|remove|drop)\s+(?:task|the|my|)?\s*(.+)',
            r'delete\s+(.+)',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, user_input)
            if match:
                task_ref = match.group(1).strip()
                task_ref = re.sub(r'\s+', ' ', task_ref)
                if task_ref:
                    return {
                        'action': IntentAction.DELETE_TASK,
                        'task_reference': task_ref,
                        'confidence': 0.9
                    }
        
        return {
            'action': IntentAction.UNKNOWN,
            'confidence': 0.3,
            'error': 'Could not identify which task to delete'
        }
