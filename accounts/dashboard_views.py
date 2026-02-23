from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.db.models import Sum, Count, Q
from orders.models import Order, OrderItem
from reservations.models import Reservation
from delivery.models import Delivery
from menu.models import MenuItem, Category
from accounts.models import CustomUser
from .forms import DeliveryRegistrationForm
from django.utils import timezone
from datetime import timedelta
from django.contrib import messages


@login_required
def dashboard_view(request):
    user = request.user

    if user.is_admin_user():
        return admin_dashboard(request)
    elif user.is_delivery():
        return delivery_dashboard(request)
    else:
        return user_dashboard(request)


def admin_dashboard(request):
    today = timezone.now().date()
    week_ago = today - timedelta(days=7)

    total_orders = Order.objects.count()
    today_orders = Order.objects.filter(created_at__date=today).count()
    pending_orders = Order.objects.filter(status='pending').count()
    total_revenue = Order.objects.filter(status='completed').aggregate(
        total=Sum('total_amount'))['total'] or 0

    total_users = CustomUser.objects.exclude(role='admin').count()
    total_items = MenuItem.objects.filter(is_available=True).count()
    pending_reservations = Reservation.objects.filter(status='pending').count()
    active_deliveries = Delivery.objects.filter(status='in_transit').count()

    recent_orders = Order.objects.select_related('user').order_by('-created_at')[:10]
    recent_reservations = Reservation.objects.select_related('user').order_by('-created_at')[:5]
    pending_reservations_list = Reservation.objects.filter(status='pending').select_related('user').order_by('reservation_date', 'reservation_time')

    # Revenue by day for last 7 days
    daily_revenue = []
    for i in range(6, -1, -1):
        day = today - timedelta(days=i)
        rev = Order.objects.filter(
            created_at__date=day, status='completed'
        ).aggregate(total=Sum('total_amount'))['total'] or 0
        daily_revenue.append({'day': day.strftime('%a'), 'revenue': float(rev)})

    # Orders by status
    order_stats = {
        'pending': Order.objects.filter(status='pending').count(),
        'confirmed': Order.objects.filter(status='confirmed').count(),
        'preparing': Order.objects.filter(status='preparing').count(),
        'ready': Order.objects.filter(status='ready').count(),
        'out_for_delivery': Order.objects.filter(status='out_for_delivery').count(),
        'completed': Order.objects.filter(status='completed').count(),
        'cancelled': Order.objects.filter(status='cancelled').count(),
    }

    top_items = OrderItem.objects.values('menu_item__name').annotate(
        total_sold=Sum('quantity')
    ).order_by('-total_sold')[:5]

    users_by_role = {
        'students': CustomUser.objects.filter(role='student').count(),
        'staff': CustomUser.objects.filter(role='staff').count(),
        'delivery': CustomUser.objects.filter(role='delivery').count(),
    }

    context = {
        'total_orders': total_orders,
        'today_orders': today_orders,
        'pending_orders': pending_orders,
        'total_revenue': total_revenue,
        'total_users': total_users,
        'total_items': total_items,
        'pending_reservations': pending_reservations,
        'active_deliveries': active_deliveries,
        'orders': recent_orders,
        'reservations': recent_reservations,
        'pending_reservations_list': pending_reservations_list,
        'ORDER_STATUS_CHOICES': Order.STATUS_CHOICES,
        'RESERVATION_STATUS_CHOICES': Reservation.STATUS_CHOICES,
        'daily_revenue': daily_revenue,
        'order_stats': order_stats,
        'top_items': top_items,
        'users_by_role': users_by_role,
        'all_users': CustomUser.objects.all().order_by('-date_joined')[:10],
        'all_menu_items': MenuItem.objects.select_related('category').all()[:10],
    }
    return render(request, 'dashboard/admin_dashboard.html', context)


@login_required
def admin_pending_reservations(request):
    if not request.user.is_admin_user():
        return redirect('dashboard')
    pending_reservations_list = Reservation.objects.filter(status='pending').select_related('user').order_by('reservation_date', 'reservation_time')
    return render(request, 'dashboard/admin_pending_reservations.html', {
        'pending_reservations_list': pending_reservations_list,
        'RESERVATION_STATUS_CHOICES': Reservation.STATUS_CHOICES,
    })


@login_required
def admin_recent_orders(request):
    if not request.user.is_admin_user():
        return redirect('dashboard')
    recent_orders = Order.objects.select_related('user').order_by('-created_at')[:20]
    return render(request, 'dashboard/admin_recent_orders.html', {
        'orders': recent_orders,
        'ORDER_STATUS_CHOICES': Order.STATUS_CHOICES,
    })


@login_required
def admin_recent_reservations(request):
    if not request.user.is_admin_user():
        return redirect('dashboard')
    recent_reservations = Reservation.objects.select_related('user').order_by('-created_at')[:20]
    return render(request, 'dashboard/admin_recent_reservations.html', {
        'reservations': recent_reservations,
        'RESERVATION_STATUS_CHOICES': Reservation.STATUS_CHOICES,
    })


@login_required
def admin_menu_overview(request):
    if not request.user.is_admin_user():
        return redirect('dashboard')
    all_menu_items = MenuItem.objects.select_related('category').all()
    return render(request, 'dashboard/admin_menu_overview.html', {
        'all_menu_items': all_menu_items,
    })


@login_required
def register_delivery_person(request):
    if not request.user.is_admin_user():
        messages.error(request, 'Access denied.')
        return redirect('dashboard')
    
    if request.method == 'POST':
        form = DeliveryRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.role = 'delivery'
            user.save()
            messages.success(request, f'Delivery person {user.username} registered successfully!')
            return redirect('dashboard')
    else:
        form = DeliveryRegistrationForm()
    
    return render(request, 'dashboard/register_delivery.html', {'form': form})




def delivery_dashboard(request):
    user = request.user
    my_deliveries = Delivery.objects.filter(
        delivery_person=user
    ).select_related('order', 'order__user').order_by('-assigned_at')

    pending_deliveries = my_deliveries.filter(status='assigned')
    in_transit = my_deliveries.filter(status='in_transit')
    completed_today = my_deliveries.filter(
        status='delivered',
        delivered_at__date=timezone.now().date()
    )

    context = {
        'my_deliveries': my_deliveries[:15],
        'pending_deliveries': pending_deliveries,
        'in_transit': in_transit,
        'completed_today': completed_today,
        'total_delivered': my_deliveries.filter(status='delivered').count(),
        'menu_items': MenuItem.objects.filter(is_available=True)[:6],
    }
    return render(request, 'dashboard/delivery_dashboard.html', context)


def user_dashboard(request):
    user = request.user
    my_orders = Order.objects.filter(user=user).order_by('-created_at')
    my_reservations = Reservation.objects.filter(user=user).order_by('-created_at')

    active_orders = my_orders.filter(
        status__in=['pending', 'confirmed', 'preparing', 'ready', 'out_for_delivery']
    )
    recent_orders = my_orders[:5]

    total_spent = my_orders.filter(status='completed').aggregate(
        total=Sum('total_amount')
    )['total'] or 0

    upcoming_reservations = my_reservations.filter(
        status__in=['pending', 'confirmed'],
        reservation_date__gte=timezone.now().date()
    )

    context = {
        'active_orders': active_orders,
        'recent_orders': recent_orders,
        'my_reservations': my_reservations[:5],
        'upcoming_reservations': upcoming_reservations,
        'total_spent': total_spent,
        'total_orders': my_orders.count(),
        'menu_items': MenuItem.objects.filter(is_available=True)[:8],
    }
    return render(request, 'dashboard/user_dashboard.html', context)
