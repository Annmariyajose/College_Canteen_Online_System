from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from menu.models import Category, MenuItem
from reservations.models import Table
from django.utils import timezone
import random

User = get_user_model()

class Command(BaseCommand):
    help = 'Seeds the database with initial data'

    def handle(self, *args, **kwargs):
        self.stdout.write('Seeding data...')

        # 1. Create Users
        if not User.objects.filter(username='admin').exists():
            admin = User.objects.create_superuser('admin', 'admin@example.com', 'admin123')
            admin.role = 'admin'
            admin.first_name = 'Canteen'
            admin.last_name = 'Manager'
            admin.save()
            self.stdout.write(self.style.SUCCESS('Admin created (admin/admin123)'))

        if not User.objects.filter(username='student1').exists():
            student = User.objects.create_user('student1', 's1@example.com', 'pass1234')
            student.role = 'student'
            student.first_name = 'Rahul'
            student.last_name = 'Sharma'
            student.department = 'Computer Science'
            student.student_id = 'CS2024001'
            student.save()
            self.stdout.write(self.style.SUCCESS('Student created (student1/pass1234)'))

        if not User.objects.filter(username='delivery1').exists():
            deliv = User.objects.create_user('delivery1', 'd1@example.com', 'pass1234')
            deliv.role = 'delivery'
            deliv.first_name = 'Arjun'
            deliv.last_name = 'Singh'
            deliv.save()
            self.stdout.write(self.style.SUCCESS('Delivery person created (delivery1/pass1234)'))

        # 2. Create Categories
        categories_data = [
            ('Breakfast', '☕', 'Start your day with fresh coffee and snacks'),
            ('Lunch', '🍱', 'Full meals for a productive afternoon'),
            ('Fast Food', '🍔', 'Quick snacks and delicious burgers'),
            ('Beverages', '🥤', 'Cold and hot drinks'),
            ('Desserts', '🍰', 'Something sweet for your soul')
        ]
        
        cats = {}
        for name, icon, desc in categories_data:
            cat, created = Category.objects.get_or_create(
                name=name, defaults={'icon': icon, 'description': desc}
            )
            cats[name] = cat

        # 3. Create Menu Items
        menu_data = [
            ('Breakfast', 'Masala Dosa', 80.00, 'Crispy fermented crepe with potato filling', True),
            ('Lunch', 'Thali Special', 150.00, 'Full meal with Dal, Paneer, Roti, Rice and sweet', True),
            ('Lunch', 'Veg Biryani', 120.00, 'Fragrant rice dish with vegetables', True),
            ('Fast Food', 'Cheese Burger', 90.00, 'Veggie patty with lots of cheese', True),
            ('Fast Food', 'French Fries', 60.00, 'Crispy salted fries', True),
            ('Beverages', 'Cold Coffee', 50.00, 'Iced coffee with chocolate syrup', True),
            ('Beverages', 'Masala Tea', 15.00, 'Traditional Indian spiced tea', True),
            ('Desserts', 'Gulab Jamun', 30.00, 'Sweet milk solids in syrup', True),
            ('Desserts', 'Ice Cream', 40.00, 'Vanilla/Chocolate scoop', True),
        ]

        for cat_name, name, price, desc, is_veg in menu_data:
            MenuItem.objects.get_or_create(
                name=name,
                defaults={
                    'category': cats[cat_name],
                    'price': price,
                    'description': desc,
                    'is_vegetarian': is_veg,
                    'rating': random.uniform(4.0, 5.0),
                    'total_reviews': random.randint(5, 50)
                }
            )

        # 4. Create Tables
        for i in range(1, 11):
            Table.objects.get_or_create(
                table_number=i,
                defaults={'capacity': random.choice([2, 4, 6]), 'location': random.choice(['Window Side', 'Main Hall', 'Corner'])}
            )

        self.stdout.write(self.style.SUCCESS('Data seeding complete!'))
