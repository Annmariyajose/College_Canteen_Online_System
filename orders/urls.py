from django.urls import path
from . import views

app_name = 'orders'

urlpatterns = [
    # Cart
    path('cart/', views.cart_view, name='cart'),
    path('cart/add/<int:item_id>/', views.add_to_cart, name='add_to_cart'),
    path('cart/update/<int:item_id>/', views.update_cart, name='update_cart'),

    # Checkout
    path('checkout/', views.checkout_view, name='checkout'),
    path('verify-payment/', views.verify_payment, name='verify_payment'),

    # User Orders
    path('my-orders/', views.order_list_view, name='order_list'),
    path('my-orders/<int:pk>/', views.order_detail_view, name='order_detail'),
    path('my-orders/<int:pk>/cancel/', views.cancel_order, name='cancel_order'),

    # Admin Orders
    path('admin/orders/', views.admin_orders_view, name='admin_orders'),
    path(
        'admin/orders/<int:pk>/update-status/',
        views.update_order_status,
        name='update_order_status'
    ),
]