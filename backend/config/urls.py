"""
URL configuration for Task Management System
"""
from django.contrib import admin
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from tasks.views import TaskViewSet, AICommandView, DemoLoginView

router = DefaultRouter()
router.register(r'tasks', TaskViewSet, basename='task')

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include(router.urls)),
    path('api/ai/command/', AICommandView.as_view(), name='ai-command'),
    path('api/auth/demo-login/', DemoLoginView.as_view(), name='demo-login'),
    path('api-auth/', include('rest_framework.urls')),
]
