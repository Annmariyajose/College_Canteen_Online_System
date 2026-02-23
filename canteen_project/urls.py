from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.shortcuts import redirect

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', lambda request: redirect('home'), name='root'),
    path('home/', include('menu.home_urls')),
    path('accounts/', include('accounts.urls')),
    path('dashboard/', include('accounts.dashboard_urls')),
    path('menu/', include('menu.urls')),
    path('orders/', include(('orders.urls', 'orders'), namespace='orders')),
    path('reservations/', include('reservations.urls')),
    path('delivery/', include('delivery.urls')),
    path('feedback/', include('feedback.urls')),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
