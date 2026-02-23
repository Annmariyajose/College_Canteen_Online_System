from django.urls import path
from . import views

urlpatterns = [
    path('', views.menu_list_view, name='menu_list'),
    path('<int:pk>/', views.menu_detail_view, name='menu_detail'),
]
