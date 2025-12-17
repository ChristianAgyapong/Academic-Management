from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


class Notification(models.Model):
    """Notification model for system-wide notifications"""
    
    NOTIFICATION_TYPES = [
        ('assignment_created', 'Assignment Created'),
        ('assignment_updated', 'Assignment Updated'),
        ('assignment_submitted', 'Assignment Submitted'),
        ('assignment_graded', 'Assignment Graded'),
        ('quiz_created', 'Quiz Created'),
        ('quiz_updated', 'Quiz Updated'),
        ('quiz_submitted', 'Quiz Submitted'),
        ('quiz_graded', 'Quiz Graded'),
        ('announcement_created', 'Announcement Created'),
        ('discussion_created', 'Discussion Created'),
        ('discussion_reply', 'Discussion Reply'),
        ('material_uploaded', 'Material Uploaded'),
        ('grade_posted', 'Grade Posted'),
        ('attendance_marked', 'Attendance Marked'),
    ]
    
    recipient = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
    sender = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sent_notifications', null=True, blank=True)
    notification_type = models.CharField(max_length=50, choices=NOTIFICATION_TYPES)
    title = models.CharField(max_length=200)
    message = models.TextField()
    link = models.CharField(max_length=500, blank=True, null=True)
    icon = models.CharField(max_length=50, default='bell')  # FontAwesome icon name
    color = models.CharField(max_length=20, default='primary')  # Bootstrap color class
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(default=timezone.now)
    
    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Notification'
        verbose_name_plural = 'Notifications'
    
    def __str__(self):
        return f"{self.title} - {self.recipient.username}"
    
    @property
    def time_since(self):
        """Return human-readable time since notification was created"""
        from django.utils.timesince import timesince
        return timesince(self.created_at)
