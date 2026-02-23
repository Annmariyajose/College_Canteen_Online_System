from django.contrib import admin
from .models import Reservation, Table


@admin.register(Table)
class TableAdmin(admin.ModelAdmin):
    list_display = ['table_number', 'capacity', 'location', 'is_available']
    list_editable = ['is_available']


@admin.register(Reservation)
class ReservationAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'reservation_date', 'reservation_time', 'num_guests', 'table', 'status']
    list_filter = ['status', 'reservation_date']
    search_fields = ['user__username', 'user__email']
    list_editable = ['status']
