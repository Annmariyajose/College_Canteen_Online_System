from django.db import models
from django.conf import settings
from menu.models import MenuItem
from orders.models import Order

class Feedback(models.Model):
    RATING_CHOICES = (
        (1, '1 - Poor'),
        (2, '2 - Fair'),
        (3, '3 - Good'),
        (4, '4 - Very Good'),
        (5, '5 - Excellent'),
    )

    CATEGORY_CHOICES = (
        ('food', 'Food Quality'),
        ('delivery', 'Delivery Speed'),
        ('service', 'Overall Service'),
        ('other', 'Other'),
    )

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='feedbacks')
    order = models.ForeignKey(Order, on_delete=models.SET_NULL, null=True, blank=True, related_name='feedbacks')
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default='service')
    rating = models.IntegerField(choices=RATING_CHOICES, default=5)
    comment = models.TextField()
    is_public = models.BooleanField(default=True)
    feedback_date = models.DateTimeField(auto_now_add=True, null=True, blank=True)  # To match schema
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Feedback by {self.user.username} - {self.rating} stars"

