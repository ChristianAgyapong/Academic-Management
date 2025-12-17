from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from .models import Notification


@login_required
def notification_list(request):
    """View all notifications"""
    notifications = request.user.notifications.all()[:50]  # Latest 50
    unread_count = request.user.notifications.filter(is_read=False).count()
    
    context = {
        'notifications': notifications,
        'unread_count': unread_count
    }
    return render(request, 'notifications/notification_list.html', context)


@login_required
def notification_api(request):
    """API endpoint for getting notifications (for AJAX)"""
    notifications = request.user.notifications.all()[:10]  # Latest 10
    unread_count = request.user.notifications.filter(is_read=False).count()
    
    notifications_data = [{
        'id': n.id,
        'title': n.title,
        'message': n.message,
        'link': n.link or '#',
        'is_read': n.is_read,
        'time_since': n.time_since,
        'notification_type': n.notification_type,
    } for n in notifications]
    
    return JsonResponse({
        'notifications': notifications_data,
        'unread_count': unread_count
    })


@login_required
def mark_as_read(request, notification_id):
    """Mark a notification as read and redirect to its link"""
    notification = get_object_or_404(Notification, id=notification_id, recipient=request.user)
    notification.is_read = True
    notification.save()
    
    # Redirect to the notification link or back to notifications list
    if notification.link:
        return redirect(notification.link)
    return redirect('notifications:list')


@login_required
def mark_all_as_read(request):
    """Mark all notifications as read"""
    request.user.notifications.filter(is_read=False).update(is_read=True)
    
    # Redirect back to where user came from or notifications list
    next_url = request.GET.get('next') or request.META.get('HTTP_REFERER') or 'notifications:list'
    return redirect(next_url)


@login_required
@require_POST
def delete_notification(request, notification_id):
    """Delete a notification"""
    notification = get_object_or_404(Notification, id=notification_id, recipient=request.user)
    notification.delete()
    return JsonResponse({'success': True})
