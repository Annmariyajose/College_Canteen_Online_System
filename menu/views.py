from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import MenuItem, Category, Review
from django.db.models import Q


def home_view(request):
    featured_items = MenuItem.objects.filter(is_available=True).order_by('-rating')[:8]
    categories = Category.objects.filter(is_active=True)
    return render(request, 'menu/home.html', {
        'featured_items': featured_items,
        'categories': categories,
    })


def menu_list_view(request):
    categories = Category.objects.filter(is_active=True).prefetch_related('items')
    selected_category = request.GET.get('category', '')
    search_query = request.GET.get('search', '')
    veg_only = request.GET.get('veg', '')

    items = MenuItem.objects.filter(is_available=True)

    frequent_items = []
    if request.user.is_authenticated:
        from orders.models import OrderItem
        # Get items from user's last 10 orders
        recent_order_items = OrderItem.objects.filter(
            order__user=request.user
        ).select_related('menu_item', 'menu_item__category').order_by('-order__created_at')[:15]
        
        # Get unique menu items
        seen_ids = set()
        for oi in recent_order_items:
            if oi.menu_item.id not in seen_ids:
                frequent_items.append(oi.menu_item)
                seen_ids.add(oi.menu_item.id)
            if len(frequent_items) >= 6:
                break

    if selected_category:
        items = items.filter(category__id=selected_category)
    if search_query:
        items = items.filter(Q(name__icontains=search_query) | Q(description__icontains=search_query))
    if veg_only:
        items = items.filter(is_vegetarian=True)

    return render(request, 'menu/menu_list.html', {
        'items': items.select_related('category'),
        'categories': categories,
        'selected_category': selected_category,
        'search_query': search_query,
        'veg_only': veg_only,
        'frequent_items': frequent_items,
    })


def menu_detail_view(request, pk):
    item = get_object_or_404(MenuItem, pk=pk)
    reviews = item.reviews.select_related('user').order_by('-created_at')
    user_review = None
    if request.user.is_authenticated:
        user_review = reviews.filter(user=request.user).first()

    if request.method == 'POST' and request.user.is_authenticated:
        rating = request.POST.get('rating')
        comment = request.POST.get('comment')
        if rating:
            Review.objects.update_or_create(
                menu_item=item, user=request.user,
                defaults={'rating': int(rating), 'comment': comment}
            )
            # Update average rating
            all_ratings = item.reviews.values_list('rating', flat=True)
            if all_ratings:
                item.rating = sum(all_ratings) / len(all_ratings)
                item.total_reviews = len(all_ratings)
                item.save()
            messages.success(request, 'Your review has been submitted!')
            return redirect('menu_detail', pk=pk)

    return render(request, 'menu/menu_detail.html', {
        'menu_item': item,
        'reviews': reviews,
        'user_review': user_review,
    })
