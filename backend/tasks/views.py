"""
API Views for Task Management
"""
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import get_object_or_404
from .models import Task
from .serializers import TaskSerializer, TaskStateTransitionSerializer
from .state_machine import TaskState, TaskStateMachine
from .ai_service import AICommandProcessor


class TaskViewSet(viewsets.ModelViewSet):
    """
    API endpoints for task management.
    All state transitions go through the centralized state machine.
    """
    serializer_class = TaskSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        """Return only tasks for the current user"""
        return Task.objects.filter(user=self.request.user)
    
    def perform_create(self, serializer):
        """Create a task with current user"""
        serializer.save(user=self.request.user)
    
    @action(detail=False, methods=['get'])
    def by_state(self, request):
        """
        Filter tasks by state.
        Query parameter: state (Not Started|In Progress|Completed)
        """
        state = request.query_params.get('state')
        
        if state and state not in TaskState.ALL_STATES:
            return Response(
                {'error': f'Invalid state. Valid states: {", ".join(TaskState.ALL_STATES)}'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        queryset = self.get_queryset()
        if state:
            queryset = queryset.filter(state=state)
        
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def transition_state(self, request, pk=None):
        """
        Transition a task to a new state.
        Request body: {"new_state": "In Progress"}
        """
        task = self.get_object()
        serializer = TaskStateTransitionSerializer(task, data=request.data, partial=True)
        
        if serializer.is_valid():
            serializer.save()
            return Response(TaskSerializer(task).data)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=True, methods=['post'])
    def start(self, request, pk=None):
        """Convenience action: Start a task (Not Started → In Progress)"""
        task = self.get_object()
        try:
            TaskStateMachine.transition(task, TaskState.IN_PROGRESS)
            task.save()
            return Response(TaskSerializer(task).data)
        except ValueError as e:
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=True, methods=['post'])
    def complete(self, request, pk=None):
        """Convenience action: Complete a task (In Progress → Completed)"""
        task = self.get_object()
        try:
            TaskStateMachine.transition(task, TaskState.COMPLETED)
            task.save()
            return Response(TaskSerializer(task).data)
        except ValueError as e:
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)


class AICommandView(APIView):
    """
    API endpoint for AI commands.
    Accepts natural language and routes to business logic.
    """
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        """
        Process an AI command.
        Request body: {"command": "add task to prepare presentation"}
        """
        command = request.data.get('command', '').strip()
        
        if not command:
            return Response(
                {'error': 'Command cannot be empty'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Process command through untrusted AI layer
        processor = AICommandProcessor(request.user)
        result = processor.execute_command(command)
        
        if result.get('success'):
            return Response(result, status=status.HTTP_200_OK)
        else:
            return Response(result, status=status.HTTP_400_BAD_REQUEST)


class DemoLoginView(APIView):
    """
    Demo login endpoint for the frontend demo.
    Accepts POST {"username":"...","password":"..."} and creates the user if missing.
    This exists so the frontend can accept any username/password for demo purposes
    while the backend uses BasicAuthentication.
    """
    permission_classes = []

    def post(self, request):
        username = request.data.get('username')
        password = request.data.get('password')

        if not username or not password:
            return Response({'error': 'username and password required'}, status=status.HTTP_400_BAD_REQUEST)

        from django.contrib.auth.models import User

        user, created = User.objects.get_or_create(username=username)
        if created:
            user.set_password(password)
            user.save()
        else:
            # If user exists, ensure password matches; if not, update it for demo convenience
            if not user.check_password(password):
                user.set_password(password)
                user.save()

        return Response({'success': True, 'username': username}, status=status.HTTP_200_OK)
