def cart_count(request):
    """Adds cart item count to all template contexts."""
    count = 0
    if request.user.is_authenticated:
        try:
            from orders.models import Cart
            cart = Cart.objects.filter(user=request.user).first()
            if cart:
                count = cart.item_count
        except Exception:
            pass
    return {'cart_count': count}
