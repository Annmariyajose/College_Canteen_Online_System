from django.urls import path
from . import views

urlpatterns = [
    path('submit/', views.submit_feedback, name='submit_feedback'),
    path('list/', views.feedback_list, name='feedback_list'),
    path('admin-feedback/', views.dashboard_feedback, name='admin_feedback'),
]
