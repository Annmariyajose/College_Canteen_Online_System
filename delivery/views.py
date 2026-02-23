from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from .models import Delivery
from orders.models import Order
from accounts.models import CustomUser


@login_required
def delivery_list_view(request):
    if not (request.user.is_delivery() or request.user.is_admin_user()):
        messages.error(request, 'Access denied.')
        return redirect('dashboard')

    if request.user.is_admin_user():
        deliveries = Delivery.objects.select_related('order', 'order__user', 'delivery_person').order_by('-assigned_at')
    else:
        deliveries = Delivery.objects.filter(delivery_person=request.user).select_related(
            'order', 'order__user').order_by('-assigned_at')

    return render(request, 'delivery/delivery_list.html', {'deliveries': deliveries})


@login_required
def delivery_detail_view(request, pk):
    if request.user.is_admin_user():
        delivery = get_object_or_404(Delivery, pk=pk)
    else:
        delivery = get_object_or_404(Delivery, pk=pk, delivery_person=request.user)
    return render(request, 'delivery/delivery_detail.html', {'delivery': delivery})


@login_required
def update_delivery_status(request, pk):
    if request.user.is_admin_user():
        delivery = get_object_or_404(Delivery, pk=pk)
    elif request.user.is_delivery():
        delivery = get_object_or_404(Delivery, pk=pk, delivery_person=request.user)
    else:
        messages.error(request, 'Access denied.')
        return redirect('dashboard')

    new_status = request.POST.get('status')
    if new_status in dict(Delivery.STATUS_CHOICES):
        delivery.status = new_status
        if new_status == 'picked_up':
            delivery.picked_up_at = timezone.now()
        elif new_status == 'delivered':
            delivery.delivered_at = timezone.now()
            delivery.order.status = 'completed'
            delivery.order.save()
        elif new_status == 'in_transit':
            delivery.order.status = 'out_for_delivery'
            delivery.order.save()
        delivery.save()
        messages.success(request, f'Delivery status updated to {delivery.get_status_display()}')
    return redirect('delivery_detail', pk=pk)


@login_required
def assign_delivery_person(request, pk):
    if not request.user.is_admin_user():
        messages.error(request, 'Access denied.')
        return redirect('dashboard')
    delivery = get_object_or_404(Delivery, pk=pk)
    person_id = request.POST.get('delivery_person_id')
    if person_id:
        person = get_object_or_404(CustomUser, pk=person_id, role='delivery')
        delivery.delivery_person = person
        delivery.save()
        messages.success(request, f'Delivery assigned to {person.get_full_name() or person.username}')
    return redirect('delivery_list')
