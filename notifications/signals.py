from django.db.models.signals import post_save.   
from django.dispatch import receiver
from django.contrib.auth.models import User
from courses.models import Assignment, Quiz, Announcement, QuizAttempt, DiscussionTopic, DiscussionReply, AssignmentSubmission
from .models import Notification

@receiver(post_save, sender=Assignment)
def create_assignment_notification(sender, instance, created, **kwargs):
    """Create notification when teacher creates or updates an assignment"""
    if created:
        # Notify all students in the section
        students = instance.section.enrollment_set.filter(status='enrolled').select_related('student__profile__user')
        
        for enrollment in students:
            Notification.objects.create(
                recipient=enrollment.student.profile.user,
                sender=instance.section.teacher.profile.user,
                title=f"New Assignment: {instance.title}",
                message=f"A new assignment has been posted in {instance.section.course.code}",
                notification_type='assignment',
                link=f"/courses/section/{instance.section.id}/assignments/",
                icon='file-alt',
                color='primary'
            )

@receiver(post_save, sender=Quiz)
def create_quiz_notification(sender, instance, created, **kwargs):
    """Create notification when teacher creates or updates a quiz"""
    if created and instance.is_visible:
        # Notify all students in the section
        students = instance.section.enrollment_set.filter(status='enrolled').select_related('student__profile__user')
        
        for enrollment in students:
            Notification.objects.create(
                recipient=enrollment.student.profile.user,
                sender=instance.section.teacher.profile.user,
                title=f"New Quiz: {instance.title}",
                message=f"A new quiz is available in {instance.section.course.code}",
                notification_type='quiz',
                link=f"/courses/section/{instance.section.id}/tests/",
                icon='question-circle',
                color='success'
            )

@receiver(post_save, sender=Announcement).   
def create_announcement_notification(sender, instance, created, **kwargs):
    """Create notification when teacher creates an announcement"""
    if created:
        # Notify all students in the section
        students = instance.section.enrollment_set.filter(status='enrolled').select_related('student__profile__user')
        
        for enrollment in students:
            Notification.objects.create(
                recipient=enrollment.student.profile.user,
                sender=instance.section.teacher.profile.user,
                title=f"New Announcement: {instance.subject}",
                message=instance.message[:100] + ('...' if len(instance.message) > 100 else ''),
                notification_type='announcement',
                link=f"/courses/section/{instance.section.id}/",
                icon='bullhorn',
                color='info'
            )

@receiver(post_save, sender=AssignmentSubmission)
def create_submission_notification(sender, instance, created, **kwargs):
    """Notify teacher when student submits an assignment and student when graded"""
    if created:
        Notification.objects.create(
            recipient=instance.assignment.section.teacher.profile.user,
            sender=instance.student.profile.user,
            title=f"New Submission: {instance.assignment.title}",
            message=f"{instance.student.profile.user.get_full_name()} submitted {instance.assignment.title}",
            notification_type='submission',
            link=f"/courses/teacher/section/{instance.assignment.section.id}/assignment/{instance.assignment.id}/submissions/",
            icon='upload',
            color='warning'
        )
    elif instance.grade is not None and not created:    
        # Notify student when their submission is graded (only if not already notified)
        existing_notification = Notification.objects.filter(
            recipient=instance.student.profile.user,
            notification_type='grade',
            link=f"/courses/section/{instance.assignment.section.id}/assignment/{instance.assignment.id}/"
        ).exists()
        
        if not existing_notification:
            Notification.objects.create(
                recipient=instance.student.profile.user,
                sender=instance.assignment.section.teacher.profile.user,
                title=f"Assignment Graded: {instance.assignment.title}",
                message=f"Your submission has been graded: {instance.grade}/{instance.assignment.max_points}",
                notification_type='grade',
                link=f"/courses/section/{instance.assignment.section.id}/assignment/{instance.assignment.id}/",
                icon='star',
                color='success'
            )

@receiver(post_save, sender=QuizAttempt)
def create_quiz_attempt_notification(sender, instance, created, **kwargs):
    """Notify teacher when student completes a quiz"""
    if instance.is_completed and created:
        Notification.objects.create(
            recipient=instance.quiz.section.teacher.profile.user,
            sender=instance.student.profile.user,
            title=f"Quiz Completed: {instance.quiz.title}",
            message=f"{instance.student.profile.user.get_full_name()} completed {instance.quiz.title} - Score: {instance.percentage}%",
            notification_type='quiz_attempt',
            link=f"/courses/section/{instance.quiz.section.id}/quiz/{instance.quiz.id}/attempts/",
            icon='check-circle',
            color='success'
        )

@receiver(post_save, sender=DiscussionTopic)
def create_discussion_topic_notification(sender, instance, created, **kwargs):
    """Notify teacher when student creates a discussion topic"""
    if created and hasattr(instance.posted_by, 'student'):
        Notification.objects.create(
            recipient=instance.section.teacher.profile.user,
            sender=instance.posted_by.user,
            title=f"New Discussion: {instance.title}",
            message=f"{instance.posted_by.user.get_full_name()} started a discussion in {instance.section.course.code}",
            notification_type='discussion',
            link=f"/courses/section/{instance.section.id}/discussions/",
            icon='comments',
            color='info'
        )

@receiver(post_save, sender=DiscussionReply)
def create_discussion_reply_notification(sender, instance, created, **kwargs):
    """Notify topic creator when someone replies to their discussion"""
    if created:
        # Don't notify if replying to own topic
        if instance.posted_by.user != instance.topic.posted_by.user:
            Notification.objects.create(
                recipient=instance.topic.posted_by.user,
                sender=instance.posted_by.user,
                title=f"New Reply: {instance.topic.title}",
                message=f"{instance.posted_by.user.get_full_name()} replied to your discussion",
                notification_type='reply',
                link=f"/courses/section/{instance.topic.section.id}/discussions/",
                icon='reply',
                color='secondary'
            )

