from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from .models import Reservation, Table
from .forms import ReservationForm
from .utils import send_reservation_email


@login_required
def reservation_list_view(request):
    reservations = Reservation.objects.filter(user=request.user).order_by('-reservation_date')
    return render(request, 'reservations/reservation_list.html', {'reservations': reservations})


@login_required
def make_reservation_view(request):
    if request.method == 'POST':
        form = ReservationForm(request.POST)
        if form.is_valid():
            reservation = form.save(commit=False)
            reservation.user = request.user
            
            # Check for available tables at this date/time
            guests = form.cleaned_data['num_guests']
            
            # Subquery to find busy tables
            busy_tables = Reservation.objects.filter(
                reservation_date=reservation.reservation_date,
                reservation_time=reservation.reservation_time,
                status__in=['pending', 'confirmed']
            ).values_list('table_id', flat=True)
            
            # Find a table that is available and has enough capacity
            available_table = Table.objects.filter(
                capacity__gte=guests,
            ).exclude(id__in=busy_tables).order_by('capacity').first()
            
            if available_table:
                reservation.table = available_table
                reservation.status = 'pending'
                reservation.save()
                
                # Send Email Notification
                send_reservation_email(reservation, request=request)

                messages.success(request, f'Reservation #{reservation.id} for Table {available_table.table_number} is pending confirmation.')
                return redirect('reservation_detail', pk=reservation.id)
            else:
                messages.error(request, 'Sorry, no tables matching your requirements are available at this time. Please try another slot.')
    else:
        form = ReservationForm()
    
    tables = Table.objects.all()
    return render(request, 'reservations/make_reservation.html', {
        'form': form, 
        'tables': tables,
        'current_date': timezone.now().date().isoformat()
    })


@login_required
def reservation_detail_view(request, pk):
    reservation = get_object_or_404(Reservation, pk=pk, user=request.user)
    return render(request, 'reservations/reservation_detail.html', {'reservation': reservation})


@login_required
def cancel_reservation_view(request, pk):
    reservation = get_object_or_404(Reservation, pk=pk, user=request.user)
    if reservation.status in ['pending', 'confirmed']:
        reservation.status = 'cancelled'
        reservation.save()
        messages.success(request, f'Reservation #{reservation.id} has been cancelled.')
    else:
        messages.error(request, 'This reservation cannot be cancelled.')
    return redirect('reservation_list')


# Admin views
@login_required
def admin_reservations_view(request):
    if not request.user.is_admin_user():
        messages.error(request, 'Access denied.')
        return redirect('dashboard')
    status_filter = request.GET.get('status', '')
    reservations = Reservation.objects.select_related('user', 'table').order_by('-created_at')
    if status_filter:
        reservations = reservations.filter(status=status_filter)
    return render(request, 'reservations/admin_reservations.html', {
        'reservations': reservations,
        'status_filter': status_filter,
        'RESERVATION_STATUS_CHOICES': Reservation.STATUS_CHOICES,
    })


@login_required
def update_reservation_status(request, pk):
    if not request.user.is_admin_user():
        messages.error(request, 'Access denied.')
        return redirect('dashboard')
    reservation = get_object_or_404(Reservation, pk=pk)
    new_status = request.POST.get('status')
    if new_status in dict(Reservation.STATUS_CHOICES):
        reservation.status = new_status
        reservation.save()
        
        # Send Email Notification on status update (e.g. Confirmed)
        send_reservation_email(reservation, request=request, subject_prefix=f"Reservation {reservation.get_status_display()}")

        messages.success(request, f'Reservation #{reservation.id} updated to {reservation.get_status_display()}')
    return redirect(request.META.get('HTTP_REFERER', 'admin_reservations'))
