from django.db import models
from accounts.models import CustomUser


class Table(models.Model):
    table_number = models.IntegerField(unique=True)
    capacity = models.IntegerField(default=4)
    location = models.CharField(max_length=100, blank=True, help_text='e.g., Window Side, Indoor')
    is_available = models.BooleanField(default=True)

    class Meta:
        ordering = ['table_number']

    def __str__(self):
        return f"Table {self.table_number} (Capacity: {self.capacity})"


class Reservation(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('confirmed', 'Confirmed'),
        ('cancelled', 'Cancelled'),
        ('completed', 'Completed'),
    ]

    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='reservations')
    table = models.ForeignKey(Table, on_delete=models.SET_NULL, null=True, blank=True, related_name='reservations')
    reservation_date = models.DateField()
    reservation_time = models.TimeField(null=True, blank=True)
    time_slot = models.CharField(max_length=50, blank=True, help_text="e.g. 12:00 PM - 1:00 PM")
    num_guests = models.IntegerField(default=1)  # Keeping original for compatibility
    number_of_seats = models.IntegerField(default=1, null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    special_requests = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-reservation_date', '-reservation_time']

    def __str__(self):
        return f"Reservation #{self.id} by {self.user.username} on {self.reservation_date}"
