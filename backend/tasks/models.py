"""
Models for Task Management System
"""
from django.db import models
from django.contrib.auth.models import User
from .state_machine import TaskState

class Task(models.Model):
    """Task model with state management"""
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='tasks')
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True, null=True)
    state = models.CharField(
        max_length=20,
        choices=TaskState.CHOICES,
        default=TaskState.NOT_STARTED
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', 'state']),
            models.Index(fields=['user', '-created_at']),
        ]
    
    def __str__(self):
        return f"{self.title} ({self.state})"
    
    def get_valid_next_states(self):
        """Get valid state transitions from current state"""
        from .state_machine import TaskStateMachine
        return TaskStateMachine.get_valid_next_states(self.state)
