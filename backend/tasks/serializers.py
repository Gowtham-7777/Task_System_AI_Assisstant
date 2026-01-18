"""
Serializers for Task Management System
"""
from rest_framework import serializers
from .models import Task
from .state_machine import TaskStateMachine

class TaskSerializer(serializers.ModelSerializer):
    """Serialize Task objects"""
    valid_next_states = serializers.SerializerMethodField()
    
    class Meta:
        model = Task
        fields = ['id', 'title', 'description', 'state', 'created_at', 'updated_at', 'valid_next_states']
        read_only_fields = ['created_at', 'updated_at', 'valid_next_states']
    
    def get_valid_next_states(self, obj):
        """Return valid next states for this task"""
        return obj.get_valid_next_states()
    
    def validate_state(self, value):
        """Validate state is one of the allowed values"""
        from .state_machine import TaskState
        if value not in TaskState.ALL_STATES:
            raise serializers.ValidationError(f"Invalid state: {value}")
        return value


class TaskStateTransitionSerializer(serializers.ModelSerializer):
    """Serialize task state transitions with validation"""
    new_state = serializers.CharField(write_only=True)
    
    class Meta:
        model = Task
        fields = ['id', 'state', 'new_state']
        read_only_fields = ['id', 'state']
    
    def validate_new_state(self, value):
        """Validate the new state"""
        from .state_machine import TaskState
        if value not in TaskState.ALL_STATES:
            raise serializers.ValidationError(f"Invalid state: {value}")
        return value
    
    def validate(self, data):
        """Validate the state transition"""
        task = self.instance
        new_state = data.get('new_state')
        
        is_valid, error_message = TaskStateMachine.is_valid_transition(task.state, new_state)
        if not is_valid:
            raise serializers.ValidationError(error_message)
        
        return data
    
    def update(self, instance, validated_data):
        """Update task state using state machine"""
        new_state = validated_data.pop('new_state')
        TaskStateMachine.transition(instance, new_state)
        instance.save()
        return instance
