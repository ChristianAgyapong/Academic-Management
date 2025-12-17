from .models import Notification
from django.contrib.auth.models import User


def create_notification(recipient, sender, notification_type, title, message, link=None, icon='bell', color='primary'):
    """Helper function to create a notification"""
    return Notification.objects.create(
        recipient=recipient,
        sender=sender,
        notification_type=notification_type,
        title=title,
        message=message,
        link=link,
        icon=icon,
        color=color
    )


def notify_students_assignment_created(assignment):
    """Notify all students when a new assignment is created"""
    section = assignment.section
    students = section.enrollment_set.filter(student__isnull=False, status='enrolled').select_related('student__profile__user')
    
    for enrollment in students:
        create_notification(
            recipient=enrollment.student.profile.user,
            sender=section.teacher.profile.user,
            notification_type='assignment_created',
            title=f'New Assignment: {assignment.title}',
            message=f'{section.teacher.profile.user.get_full_name()} posted a new assignment in {section.course.code}',
            link=f'/courses/section/{section.id}/assignments/'
        )


def notify_students_quiz_created(quiz):
    """Notify all students when a new quiz is created"""
    section = quiz.section
    students = section.enrollment_set.filter(student__isnull=False, status='enrolled').select_related('student__profile__user')
    
    for enrollment in students:
        create_notification(
            recipient=enrollment.student.profile.user,
            sender=section.teacher.profile.user,
            notification_type='quiz_created',
            title=f'New Quiz: {quiz.title}',
            message=f'{section.teacher.profile.user.get_full_name()} created a new quiz in {section.course.code}',
            link=f'/courses/section/{section.id}/tests/'
        )


def notify_teacher_assignment_submitted(submission):
    """Notify teacher when a student submits an assignment"""
    assignment = submission.assignment
    section = assignment.section
    
    create_notification(
        recipient=section.teacher.profile.user,
        sender=submission.student.profile.user,
        notification_type='assignment_submitted',
        title=f'Assignment Submitted: {assignment.title}',
        message=f'{submission.student.profile.user.get_full_name()} submitted {assignment.title}',
        link=f'/courses/section/{section.id}/assignment-submissions/{assignment.id}/'
    )


def notify_teacher_quiz_submitted(quiz_attempt):
    """Notify teacher when a student completes a quiz"""
    quiz = quiz_attempt.quiz
    section = quiz.section
    
    create_notification(
        recipient=section.teacher.profile.user,
        sender=quiz_attempt.student.profile.user,
        notification_type='quiz_submitted',
        title=f'Quiz Completed: {quiz.title}',
        message=f'{quiz_attempt.student.profile.user.get_full_name()} completed {quiz.title} - Score: {quiz_attempt.percentage}%',
        link=f'/courses/section/{section.id}/quiz-attempts/{quiz.id}/'
    )


def notify_student_assignment_graded(submission):
    """Notify student when their assignment is graded"""
    assignment = submission.assignment
    section = assignment.section
    
    create_notification(
        recipient=submission.student.profile.user,
        sender=section.teacher.profile.user,
        notification_type='assignment_graded',
        title=f'Assignment Graded: {assignment.title}',
        message=f'Your assignment has been graded. Score: {submission.score}/{assignment.points}',
        link=f'/courses/section/{section.id}/assignments/'
    )


def notify_students_announcement_created(announcement):
    """Notify all students when a new announcement is posted"""
    section = announcement.section
    students = section.enrollment_set.filter(student__isnull=False, status='enrolled').select_related('student__profile__user')
    
    for enrollment in students:
        create_notification(
            recipient=enrollment.student.profile.user,
            sender=section.teacher.profile.user,
            notification_type='announcement_created',
            title=f'New Announcement: {announcement.title}',
            message=announcement.message[:100] + ('...' if len(announcement.message) > 100 else ''),
            link=f'/courses/section/{section.id}/'
        )


def notify_topic_participants_reply(reply):
    """Notify discussion topic participants when someone replies"""
    topic = reply.topic
    section = topic.section
    
    # Get all users who have participated in this discussion
    participants = set()
    participants.add(topic.posted_by.user)  # Topic creator
    
    for r in topic.replies.all():
        participants.add(r.posted_by.user)
    
    # Remove the person who just replied
    participants.discard(reply.posted_by.user)
    
    for user in participants:
        create_notification(
            recipient=user,
            sender=reply.posted_by.user,
            notification_type='discussion_reply',
            title=f'New Reply: {topic.title}',
            message=f'{reply.posted_by.user.get_full_name()} replied to "{topic.title}"',
            link=f'/courses/section/{section.id}/discussion/{topic.id}/'
        )
