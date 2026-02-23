from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.db.models import Sum
from .models import Order, OrderItem, Cart, CartItem
from menu.models import MenuItem


# =========================
# CART
# =========================

@login_required
def cart_view(request):
    cart, _ = Cart.objects.get_or_create(user=request.user)
    return render(request, 'orders/cart.html', {'cart': cart})


@login_required
@require_POST
def add_to_cart(request, item_id):
    """
    AJAX Add to Cart
    Returns JSON only. No redirect.
    """
    menu_item = get_object_or_404(MenuItem, pk=item_id, is_available=True)
    cart, _ = Cart.objects.get_or_create(user=request.user)

    cart_item, created = CartItem.objects.get_or_create(
        cart=cart,
        menu_item=menu_item
    )

    if not created:
        cart_item.quantity += 1
        cart_item.save()

    messages.success(request, f'{menu_item.name} added to cart!')
    return redirect(request.META.get('HTTP_REFERER', 'menu_list'))


@login_required
@require_POST
def update_cart(request, item_id):
    cart_item = get_object_or_404(
        CartItem,
        pk=item_id,
        cart__user=request.user
    )

    action = request.POST.get('action')

    if action == 'increase':
        cart_item.quantity += 1
        cart_item.save()

    elif action == 'decrease':
        if cart_item.quantity > 1:
            cart_item.quantity -= 1
            cart_item.save()
        else:
            cart_item.delete()

    elif action == 'remove':
        cart_item.delete()

    return redirect('orders:cart')


import razorpay
from django.conf import settings

# =========================
# CHECKOUT
# =========================

@login_required
def checkout_view(request):
    cart, _ = Cart.objects.get_or_create(user=request.user)

    if not cart.cart_items.exists():
        messages.warning(request, 'Your cart is empty!')
        return redirect('menu_list')

    if request.method == 'POST':
        order_type = request.POST.get('order_type', 'dine_in')
        payment_method = request.POST.get('payment_method', 'cash')
        delivery_address = request.POST.get('delivery_address', '')
        special_instructions = request.POST.get('special_instructions', '')

        order = Order.objects.create(
            user=request.user,
            order_type=order_type,
            payment_method=payment_method,
            delivery_address=delivery_address,
            special_instructions=special_instructions,
        )

        for cart_item in cart.cart_items.all():
            OrderItem.objects.create(
                order=order,
                menu_item=cart_item.menu_item,
                quantity=cart_item.quantity,
                price=cart_item.menu_item.price,
            )

        order.calculate_total()

        # Handle Payment
        if payment_method == 'cash':
            order.status = 'confirmed'
            order.save()
            
            # Delivery handling
            if order_type == 'delivery':
                from delivery.models import Delivery
                from accounts.models import CustomUser

                delivery_person = CustomUser.objects.filter(
                    role='delivery',
                    is_available=True
                ).first()

                Delivery.objects.create(
                    order=order,
                    delivery_person=delivery_person,
                    delivery_address=delivery_address,
                )

            # Clear cart
            cart.cart_items.all().delete()
            messages.success(request, f'Order #{order.id} placed successfully with Cash on Delivery!')
            return redirect('orders:order_detail', pk=order.id)
        
        else:
            # Razorpay / Card / UPI (All using Razorpay integration)
            client = razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))
            
            data = {
                "amount": int(order.total_amount * 100),  # Amount in paise
                "currency": "INR",
                "receipt": f"order_{order.id}",
                "payment_capture": "1"
            }
            
            try:
                razorpay_order = client.order.create(data=data)
                order.razorpay_order_id = razorpay_order['id']
                order.save()
                
                context = {
                    'order': order,
                    'razorpay_order_id': razorpay_order['id'],
                    'razorpay_merchant_key': settings.RAZORPAY_KEY_ID,
                    'razorpay_amount': data['amount'],
                    'currency': "INR",
                    'callback_url': request.build_absolute_uri('/orders/verify-payment/'),
                }
                return render(request, 'orders/payment.html', context)
            except Exception as e:
                order.delete() # Cleanup if razorpay fails
                messages.error(request, f'Error creating payment: {str(e)}')
                return redirect('orders:checkout')

    return render(request, 'orders/checkout.html', {'cart': cart, 'RAZORPAY_KEY_ID': settings.RAZORPAY_KEY_ID})


@login_required
@require_POST
def verify_payment(request):
    razorpay_payment_id = request.POST.get('razorpay_payment_id')
    razorpay_order_id = request.POST.get('razorpay_order_id')
    razorpay_signature = request.POST.get('razorpay_signature')

    client = razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))

    params_dict = {
        'razorpay_order_id': razorpay_order_id,
        'razorpay_payment_id': razorpay_payment_id,
        'razorpay_signature': razorpay_signature
    }

    try:
        client.utility.verify_payment_signature(params_dict)
        order = get_object_or_404(Order, razorpay_order_id=razorpay_order_id)
        order.payment_status = 'completed'
        order.status = 'confirmed'
        order.razorpay_payment_id = razorpay_payment_id
        order.razorpay_signature = razorpay_signature
        order.save()

        # Handle Delivery for online payment
        if order.order_type == 'delivery':
            from delivery.models import Delivery
            from accounts.models import CustomUser

            delivery_person = CustomUser.objects.filter(
                role='delivery',
                is_available=True
            ).first()

            Delivery.objects.create(
                order=order,
                delivery_person=delivery_person,
                delivery_address=order.delivery_address,
            )

        # Clear cart
        cart, _ = Cart.objects.get_or_create(user=request.user)
        cart.cart_items.all().delete()

        messages.success(request, 'Payment successful! Order confirmed.')
        return redirect('orders:order_detail', pk=order.id)
    except Exception as e:
        messages.error(request, 'Payment verification failed.')
        return redirect('orders:cart')


# =========================
# USER ORDERS
# =========================

@login_required
def order_list_view(request):
    orders = Order.objects.filter(
        user=request.user
    ).prefetch_related('items__menu_item')

    return render(request, 'orders/order_list.html', {'orders': orders})


@login_required
def order_detail_view(request, pk):
    order = get_object_or_404(Order, pk=pk, user=request.user)
    return render(request, 'orders/order_detail.html', {'order': order})


@login_required
def cancel_order(request, pk):
    order = get_object_or_404(Order, pk=pk, user=request.user)

    if order.status in ['pending', 'confirmed']:
        order.status = 'cancelled'
        order.save()
        messages.success(request, f'Order #{order.id} has been cancelled.')
    else:
        messages.error(request, 'This order cannot be cancelled.')

    return redirect('orders:order_detail', pk=pk)


# =========================
# ADMIN
# =========================

@login_required
def admin_orders_view(request):
    if not request.user.is_admin_user():
        messages.error(request, 'Access denied.')
        return redirect('dashboard')

    status_filter = request.GET.get('status', '')

    orders = Order.objects.select_related('user') \
        .prefetch_related('items') \
        .order_by('-created_at')

    if status_filter:
        orders = orders.filter(status=status_filter)

    return render(request, 'orders/admin_orders.html', {
        'orders': orders,
        'status_filter': status_filter
    })


@login_required
def update_order_status(request, pk):
    if not request.user.is_admin_user():
        return JsonResponse({'error': 'Permission denied'}, status=403)

    order = get_object_or_404(Order, pk=pk)

    new_status = request.POST.get('status')

    if new_status in dict(Order.STATUS_CHOICES):
        order.status = new_status
        order.save()

        messages.success(
            request,
            f'Order #{order.id} status updated to {order.get_status_display()}'
        )

    return redirect(request.META.get('HTTP_REFERER', 'orders:admin_orders'))