from .models import Notification

def notifications_processor(request):
    """Add notification data to all templates"""
    if request.user.is_authenticated:
        recent_notifications = Notification.objects.filter(
            recipient=request.user
        ).order_by('-created_at')[:5]
        
        unread_count = Notification.objects.filter(
            recipient=request.user,
            is_read=False
        ).count()
        
        return {
            'recent_notifications': recent_notifications,
            'unread_notifications_count': unread_count,
        }
    
    return {
        'recent_notifications': [],
        'unread_notifications_count': 0,
    }
