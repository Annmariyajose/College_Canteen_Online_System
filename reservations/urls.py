from django.urls import path
from . import views

urlpatterns = [
    path('', views.reservation_list_view, name='reservation_list'),
    path('make/', views.make_reservation_view, name='make_reservation'),
    path('<int:pk>/', views.reservation_detail_view, name='reservation_detail'),
    path('<int:pk>/cancel/', views.cancel_reservation_view, name='cancel_reservation'),
    path('admin/reservations/', views.admin_reservations_view, name='admin_reservations'),
    path('admin/reservations/<int:pk>/update/', views.update_reservation_status, name='update_reservation_status'),
]
