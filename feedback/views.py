from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Feedback
from .forms import FeedbackForm

@login_required
def submit_feedback(request):
    if request.method == 'POST':
        form = FeedbackForm(request.POST)
        if form.is_valid():
            feedback = form.save(commit=False)
            feedback.user = request.user
            feedback.save()
            messages.success(request, "Thank you for your feedback! It helps us improve our services.")
            return redirect('feedback_list')
    else:
        form = FeedbackForm()
    return render(request, 'feedback/submit_feedback.html', {'form': form})

@login_required
def feedback_list(request):
    feedbacks = Feedback.objects.filter(is_public=True).order_by('-created_at')
    return render(request, 'feedback/feedback_list.html', {'feedbacks': feedbacks})

from django.db.models import Avg, Count

@login_required
def dashboard_feedback(request):
    if not request.user.is_staff:
        return redirect('home')
    
    feedbacks = Feedback.objects.all().order_by('-created_at')
    
    # Analytics
    stats = {
        'avg_rating': Feedback.objects.aggregate(Avg('rating'))['rating__avg'] or 0,
        'total_feedbacks': feedbacks.count(),
        'category_counts': Feedback.objects.values('category').annotate(count=Count('category')),
        'rating_dist': Feedback.objects.values('rating').annotate(count=Count('rating')).order_by('rating'),
    }
    
    return render(request, 'feedback/admin_feedback.html', {
        'feedbacks': feedbacks,
        'stats': stats
    })
