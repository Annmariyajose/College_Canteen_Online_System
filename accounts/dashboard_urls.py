from django.urls import path
from . import dashboard_views

urlpatterns = [
    path('', dashboard_views.dashboard_view, name='dashboard'),
    path('pending-reservations/', dashboard_views.admin_pending_reservations, name='admin_pending_reservations'),
    path('recent-orders/', dashboard_views.admin_recent_orders, name='admin_recent_orders'),
    path('recent-reservations/', dashboard_views.admin_recent_reservations, name='admin_recent_reservations'),
    path('menu-overview/', dashboard_views.admin_menu_overview, name='admin_menu_overview'),
    path('register-delivery/', dashboard_views.register_delivery_person, name='register_delivery_person'),


]
