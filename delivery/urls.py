from django.urls import path
from . import views

urlpatterns = [
    path('', views.delivery_list_view, name='delivery_list'),
    path('<int:pk>/', views.delivery_detail_view, name='delivery_detail'),
    path('<int:pk>/update-status/', views.update_delivery_status, name='update_delivery_status'),
    path('<int:pk>/assign/', views.assign_delivery_person, name='assign_delivery'),
]
