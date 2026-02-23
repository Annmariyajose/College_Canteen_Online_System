from django.contrib.auth.models import AbstractUser
from django.db import models


class CustomUser(AbstractUser):
    ROLE_CHOICES = [
        ('student', 'Student'),
        ('staff', 'Staff'),
        ('delivery', 'Delivery Person'),
        ('admin', 'Admin'),
    ]

    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='student')
    name = models.CharField(max_length=255, blank=True, help_text="Full name of the user")
    phone = models.CharField(max_length=15, blank=True)
    profile_picture = models.ImageField(upload_to='profiles/', blank=True, null=True)
    address = models.TextField(blank=True)
    department = models.CharField(max_length=100, blank=True)  # For staff/students
    employee_id = models.CharField(max_length=50, blank=True)  # For staff
    student_id = models.CharField(max_length=50, blank=True)  # For students
    is_available = models.BooleanField(default=True)  # For delivery person

    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"

    def is_student(self):
        return self.role == 'student'

    def is_staff_member(self):
        return self.role == 'staff'

    def is_delivery(self):
        return self.role == 'delivery'

    def is_admin_user(self):
        return self.role == 'admin' or self.is_superuser
