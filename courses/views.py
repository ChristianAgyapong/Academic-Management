from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.decorators.http import require_POST
from django.http import JsonResponse
from .models import Course, Section, Enrollment, Material, MaterialView, Assignment, AssignmentSubmission, Lesson, LessonView, Quiz, QuizAttempt, QuizAnswer, QuizChoice, QuizQuestion, GradeBook
from accounts.models import Profile, Student, Teacher, UserRole
from django.db.models import Count, Avg, Q, Max

# Create your views here.

@login_required
def course_list_view(request):
    courses = Course.objects.filter(is_active=True)
    return render(request, 'courses/course_list.html', {'courses': courses})

@login_required
def enroll_course_view(request, section_id):
    # Placeholder - implement enrollment logic
    messages.info(request, 'Enrollment feature coming soon!')
    return redirect('courses:course_list')

@login_required
def my_courses_view(request):
    # Placeholder - implement student course view
    return render(request, 'courses/my_courses.html', {})

@login_required
def section_detail_view(request, section_id):
    """Student section detail view with course materials, assignments, and info"""
    from django.utils import timezone
    from grades.models import Grade
    from attendance.models import Attendance, AttendanceSession
    
    section = get_object_or_404(Section, id=section_id)
    
    # Check if user is enrolled in this section
    profile = get_object_or_404(Profile, user=request.user)
    if profile.role == 'student':
        enrollment = Enrollment.objects.filter(
            student__profile=profile, 
            section=section
        ).first()
        if not enrollment:
            messages.error(request, "You are not enrolled in this section.")
            return redirect('accounts:dashboard')
    
    # Get course materials
    materials = Material.objects.filter(
        section=section, 
        is_visible=True
    ).order_by('-upload_date')
    
    # Get assignments
    assignments = Assignment.objects.filter(
        section=section
    ).order_by('due_date')
    
    # Get enrollment count
    enrollment_count = Enrollment.objects.filter(
        section=section, 
        status='enrolled'
    ).count()
    
    # Get student's attendance rate (if student)
    attendance_rate = 0
    if profile.role == 'student':
        total_sessions = AttendanceSession.objects.filter(
            section=section
        ).count()
        
        if total_sessions > 0:
            attended_sessions = Attendance.objects.filter(
                session__section=section,
                student__profile=profile,
                status__in=['present', 'late']  # Count both present and late as attended
            ).count()
            attendance_rate = round((attended_sessions / total_sessions) * 100, 1)
    
    context = {
        'section': section,
        'materials': materials,
        'assignments': assignments,
        'enrollment_count': enrollment_count,
        'materials_count': materials.count(),
        'assignments_count': assignments.count(),
        'attendance_rate': attendance_rate,
        'today': timezone.now().date(),
        'profile': profile,
    }
    
    # Redirect to the clean overview page instead of the old section_detail template
    return redirect('courses:section_overview', section_id=section_id)

# ==================== SECTION-SPECIFIC VIEWS ====================

@login_required
def section_overview_view(request, section_id):
    """Main overview page for a course section"""
    from django.utils import timezone
    
    section = get_object_or_404(Section, id=section_id)
    profile = get_object_or_404(Profile, user=request.user)
    
    # Check enrollment
    if profile.role == 'student':
        enrollment = Enrollment.objects.filter(
            student__profile=profile, 
            section=section
        ).first()
        if not enrollment:
            messages.error(request, "You are not enrolled in this section.")
            return redirect('accounts:dashboard')
    
    # Get course statistics
    enrollments = Enrollment.objects.filter(section=section, status='enrolled')
    total_students = enrollments.count()
    
    # Get actual assignments count
    total_assignments = Assignment.objects.filter(section=section).count()
    
    # Get actual materials count (using as announcements proxy)
    total_announcements = Material.objects.filter(section=section, is_visible=True).count()
    
    # Get recent announcements/materials for display
    recent_announcements = Material.objects.filter(
        section=section, 
        is_visible=True
    ).order_by('-upload_date')[:3]
    
    # Get semester info
    semester_name = f"{section.semester.name}" if section.semester else "Current Semester"
    
    context = {
        'section': section,
        'profile': profile,
        'page_title': 'Overview',
        'page_description': 'Course information and recent activity',
        'total_students': total_students,
        'total_assignments': total_assignments,
        'total_announcements': total_announcements,
        'recent_announcements': recent_announcements,
        'semester_name': semester_name,
    }
    
    return render(request, 'courses/section_overview.html', context)

@login_required
def section_syllabus_view(request, section_id):
    """Course syllabus and curriculum view"""
    from django.utils import timezone
    
    section = get_object_or_404(Section, id=section_id)
    profile = get_object_or_404(Profile, user=request.user)
    
    # Check enrollment
    if profile.role == 'student':
        enrollment = Enrollment.objects.filter(
            student__profile=profile, 
            section=section
        ).first()
        if not enrollment:
            messages.error(request, "You are not enrolled in this section.")
            return redirect('accounts:dashboard')
    
    # Get course materials organized by type
    materials = Material.objects.filter(
        section=section, 
        is_visible=True
    ).order_by('-upload_date')
    
    # Get enrollment count
    enrollment_count = Enrollment.objects.filter(
        section=section,
        status='enrolled'
    ).count()
    
    # Get learning objectives, assessment methods, and policies from course
    learning_objectives = section.course.learning_objectives.all()
    assessment_methods = section.course.assessment_methods.all()
    course_policies = section.course.policies.all()
    
    context = {
        'section': section,
        'materials': materials,
        'enrollment_count': enrollment_count,
        'learning_objectives': learning_objectives,
        'assessment_methods': assessment_methods,
        'course_policies': course_policies,
        'profile': profile,
        'page_title': 'Syllabus',
    }
    
    return render(request, 'courses/section_syllabus.html', context)

@login_required
def section_lessons_view(request, section_id):
    """Course lessons and lecture materials view with progress tracking"""
    from django.utils import timezone
    
    section = get_object_or_404(Section, id=section_id)
    profile = get_object_or_404(Profile, user=request.user)
    
    # Check enrollment
    student = None
    if profile.role == 'student':
        enrollment = Enrollment.objects.filter(
            student__profile=profile, 
            section=section
        ).first()
        if not enrollment:
            messages.error(request, "You are not enrolled in this section.")
            return redirect('accounts:dashboard')
        
        try:
            student = Student.objects.get(profile=profile)
        except Student.DoesNotExist:
            pass
    
    # Get lesson type filter from query params
    lesson_type = request.GET.get('type', 'all')
    
    # Get lessons based on filter
    lessons = section.lessons.filter(is_visible=True)
    
    if lesson_type == 'video':
        lessons = lessons.filter(lesson_type='video')
    elif lesson_type == 'reading':
        lessons = lessons.filter(lesson_type='reading')
    
    # Attach viewing status to each lesson
    if student:
        lesson_views = LessonView.objects.filter(
            student=student,
            lesson__in=lessons
        ).select_related('lesson')
        
        views_dict = {view.lesson_id: view for view in lesson_views}
        
        for lesson in lessons:
            lesson.view_status = views_dict.get(lesson.id)
    
    # Count lessons by type
    total_lessons = section.lessons.filter(is_visible=True).count()
    video_lessons = section.lessons.filter(is_visible=True, lesson_type='video').count()
    reading_lessons = section.lessons.filter(is_visible=True, lesson_type='reading').count()
    
    # Calculate progress statistics
    completed_count = 0
    remaining_count = total_lessons
    
    if student:
        all_lessons = section.lessons.filter(is_visible=True)
        completed_count = LessonView.objects.filter(
            student=student,
            lesson__in=all_lessons,
            is_completed=True
        ).count()
        remaining_count = total_lessons - completed_count
    
    progress_percentage = (completed_count / total_lessons * 100) if total_lessons > 0 else 0
    
    context = {
        'section': section,
        'lessons': lessons,
        'total_lessons': total_lessons,
        'video_lessons': video_lessons,
        'reading_lessons': reading_lessons,
        'current_filter': lesson_type,
        'profile': profile,
        'page_title': 'Lessons',
        'completed_count': completed_count,
        'remaining_count': remaining_count,
        'progress_percentage': int(progress_percentage),
    }
    
    return render(request, 'courses/section_lessons.html', context)

@login_required
def section_calendar_view(request, section_id):
    """Course calendar and schedule view"""
    from django.utils import timezone
    from datetime import datetime, timedelta
    import calendar
    
    section = get_object_or_404(Section, id=section_id)
    profile = get_object_or_404(Profile, user=request.user)
    
    # Check enrollment
    if profile.role == 'student':
        enrollment = Enrollment.objects.filter(
            student__profile=profile, 
            section=section
        ).first()
        if not enrollment:
            messages.error(request, "You are not enrolled in this section.")
            return redirect('accounts:dashboard')
    
    # Get current month and year from query params or use current
    current_date = timezone.now()
    month = int(request.GET.get('month', current_date.month))
    year = int(request.GET.get('year', current_date.year))
    
    # Get calendar for the month
    cal = calendar.monthcalendar(year, month)
    month_name = calendar.month_name[month]
    
    # Get all events for the section (calendar events + assignments)
    calendar_events = section.calendar_events.filter(
        is_visible=True,
        event_date__year=year,
        event_date__month=month
    )
    
    # Get upcoming assignments
    upcoming_assignments = Assignment.objects.filter(
        section=section,
        due_date__gte=timezone.now()
    ).order_by('due_date')[:10]
    
    # Get upcoming calendar events
    upcoming_events = section.calendar_events.filter(
        is_visible=True,
        event_date__gte=timezone.now().date()
    ).order_by('event_date', 'start_time')[:10]
    
    # Create events dictionary for calendar display
    events_by_date = {}
    for event in calendar_events:
        day = event.event_date.day
        if day not in events_by_date:
            events_by_date[day] = []
        events_by_date[day].append(event)
    
    # Create calendar with events for template
    calendar_with_events = []
    for week in cal:
        week_data = []
        for day in week:
            day_events = events_by_date.get(day, []) if day != 0 else []
            week_data.append({
                'day': day,
                'events': day_events
            })
        calendar_with_events.append(week_data)
    
    # Previous and next month
    prev_month = month - 1 if month > 1 else 12
    prev_year = year if month > 1 else year - 1
    next_month = month + 1 if month < 12 else 1
    next_year = year if month < 12 else year + 1
    
    context = {
        'section': section,
        'calendar': cal,
        'calendar_with_events': calendar_with_events,
        'month': month,
        'year': year,
        'month_name': month_name,
        'events_by_date': events_by_date,
        'upcoming_assignments': upcoming_assignments,
        'upcoming_events': upcoming_events,
        'prev_month': prev_month,
        'prev_year': prev_year,
        'next_month': next_month,
        'next_year': next_year,
        'current_date': current_date,
        'profile': profile,
        'page_title': 'Calendar',
    }
    
    return render(request, 'courses/section_calendar.html', context)

@login_required
def section_announcements_view(request, section_id):
    """Course announcements view"""
    from django.utils import timezone
    
    section = get_object_or_404(Section, id=section_id)
    profile = get_object_or_404(Profile, user=request.user)
    
    # Check enrollment
    if profile.role == 'student':
        enrollment = Enrollment.objects.filter(
            student__profile=profile, 
            section=section
        ).first()
        if not enrollment:
            messages.error(request, "You are not enrolled in this section.")
            return redirect('accounts:dashboard')
    
    # Get filter parameter (default to all)
    filter_param = request.GET.get('filter', 'all')
    
    # Fetch announcements based on filter
    announcements = section.announcements.filter(is_visible=True)
    
    if filter_param == '30':
        from datetime import timedelta
        days_ago_30 = timezone.now() - timedelta(days=30)
        announcements = announcements.filter(posted_date__gte=days_ago_30)
    elif filter_param == '60':
        from datetime import timedelta
        days_ago_60 = timezone.now() - timedelta(days=60)
        announcements = announcements.filter(posted_date__gte=days_ago_60)
    elif filter_param == '365':
        from datetime import timedelta
        days_ago_365 = timezone.now() - timedelta(days=365)
        announcements = announcements.filter(posted_date__gte=days_ago_365)
    
    announcements = announcements.order_by('-posted_date')
    
    context = {
        'section': section,
        'profile': profile,
        'announcements': announcements,
        'current_filter': filter_param,
        'page_title': 'Announcements',
    }
    
    return render(request, 'courses/section_announcements.html', context)

@login_required
def section_resources_view(request, section_id):
    """Course resources and materials view with tracking"""
    from django.utils import timezone
    
    section = get_object_or_404(Section, id=section_id)
    profile = get_object_or_404(Profile, user=request.user)
    
    # Check enrollment
    student = None
    if profile.role == 'student':
        enrollment = Enrollment.objects.filter(
            student__profile=profile, 
            section=section
        ).first()
        if not enrollment:
            messages.error(request, "You are not enrolled in this section.")
            return redirect('accounts:dashboard')
        
        try:
            student = Student.objects.get(profile=profile)
        except Student.DoesNotExist:
            pass
    
    # Get course materials
    materials = Material.objects.filter(
        section=section, 
        is_visible=True
    ).order_by('-upload_date')
    
    # Attach viewing status to each material
    if student:
        material_views = MaterialView.objects.filter(
            student=student,
            material__in=materials
        ).select_related('material')
        
        views_dict = {view.material_id: view for view in material_views}
        
        for material in materials:
            material.view_status = views_dict.get(material.id)
    
    # Calculate progress statistics
    total_materials = materials.count()
    completed_count = 0
    viewed_count = 0
    
    if student:
        completed_count = MaterialView.objects.filter(
            student=student,
            material__in=materials,
            is_completed=True
        ).count()
        
        viewed_count = MaterialView.objects.filter(
            student=student,
            material__in=materials
        ).count()
    
    progress_percentage = (completed_count / total_materials * 100) if total_materials > 0 else 0
    
    context = {
        'section': section,
        'materials': materials,
        'profile': profile,
        'page_title': 'Resources',
        'total_materials': total_materials,
        'completed_count': completed_count,
        'viewed_count': viewed_count,
        'progress_percentage': int(progress_percentage),
    }
    
    return render(request, 'courses/section_resources.html', context)

@login_required
def section_discussions_view(request, section_id):
    """Course discussions and forums view"""
    from django.utils import timezone
    from django.db.models import Count
    
    section = get_object_or_404(Section, id=section_id)
    profile = get_object_or_404(Profile, user=request.user)
    
    # Check enrollment
    if profile.role == 'student':
        enrollment = Enrollment.objects.filter(
            student__profile=profile, 
            section=section
        ).first()
        if not enrollment:
            messages.error(request, "You are not enrolled in this section.")
            return redirect('accounts:dashboard')
    
    # Get filter parameter
    filter_param = request.GET.get('filter', 'all')
    
    # Fetch discussion topics
    topics = section.discussion_topics.filter(is_visible=True).annotate(
        replies_count=Count('replies')
    )
    
    if filter_param == 'my':
        topics = topics.filter(posted_by=profile)
    elif filter_param == 'unread':
        # For now, show all topics (can implement read tracking later)
        pass
    
    topics = topics.order_by('-is_pinned', '-posted_date')
    
    # Calculate total posts (topics + all replies)
    total_topics = topics.count()
    total_posts = total_topics + sum(topic.replies_count for topic in topics)
    
    context = {
        'section': section,
        'profile': profile,
        'topics': topics,
        'total_topics': total_topics,
        'total_posts': total_posts,
        'current_filter': filter_param,
        'page_title': 'Discussions',
    }
    
    return render(request, 'courses/section_discussions.html', context)

@login_required
def section_assignments_view(request, section_id):
    """Course assignments view with statistics"""
    from django.utils import timezone
    from django.db.models import Q, Count, Avg
    
    section = get_object_or_404(Section, id=section_id)
    profile = get_object_or_404(Profile, user=request.user)
    
    # Check enrollment for students
    if profile.role == 'student':
        enrollment = Enrollment.objects.filter(
            student__profile=profile, 
            section=section
        ).first()
        if not enrollment:
            messages.error(request, "You are not enrolled in this section.")
            return redirect('accounts:dashboard')
    # Check if teacher owns this section
    elif profile.role in ['teacher', 'admin']:
        if profile.role == 'teacher':
            teacher = Teacher.objects.filter(profile=profile).first()
            if not teacher or section.teacher != teacher:
                messages.error(request, "You do not have permission to access this section.")
                return redirect('accounts:dashboard')
    
    # Get filter parameter
    filter_param = request.GET.get('filter', 'all')
    
    # Get all assignments
    assignments = section.assignments.filter(is_visible=True)
    
    # Apply filters
    now = timezone.now()
    if filter_param == 'pending':
        assignments = assignments.filter(due_date__gt=now)
    elif filter_param == 'overdue':
        assignments = assignments.filter(due_date__lt=now)
    elif filter_param == 'due_today':
        assignments = assignments.filter(
            due_date__date=now.date()
        )
    
    assignments = assignments.order_by('due_date')
    
    # Get student and their submissions
    student = None
    submissions_dict = {}
    if profile.role == 'student':
        try:
            student = Student.objects.get(profile=profile)
            # Get all submissions for this student in these assignments
            submissions = AssignmentSubmission.objects.filter(
                student=student,
                assignment__in=assignments
            ).select_related('assignment')
            # Create a dictionary for quick lookup
            submissions_dict = {sub.assignment_id: sub for sub in submissions}
            
            # Attach submission to each assignment
            for assignment in assignments:
                assignment.submission = submissions_dict.get(assignment.id)
        except Student.DoesNotExist:
            pass
    
    # Calculate statistics
    all_assignments = section.assignments.filter(is_visible=True)
    total_assignments = all_assignments.count()
    pending_assignments = all_assignments.filter(due_date__gt=now).count()
    overdue_assignments = all_assignments.filter(due_date__lt=now).count()
    
    # Get student submissions to calculate completed count
    completed = 0
    if profile.role == 'student' and student:
        # Count assignments that have been submitted
        completed = AssignmentSubmission.objects.filter(
            student=student,
            assignment__in=all_assignments
        ).count()
    
    # Calculate progress percentage
    progress_percentage = (completed / total_assignments * 100) if total_assignments > 0 else 0
    
    # Teacher-specific data
    if profile.role in ['teacher', 'admin']:
        # Get submission statistics for each assignment
        for assignment in assignments:
            submissions = AssignmentSubmission.objects.filter(assignment=assignment)
            assignment.total_submissions = submissions.count()
            assignment.graded_count = submissions.filter(grade__isnull=False).count()
            assignment.pending_count = submissions.filter(grade__isnull=True).count()
            assignment.avg_grade = submissions.filter(grade__isnull=False).aggregate(Avg('grade'))['grade__avg'] or 0
        
        # Get total enrolled students
        total_students = Enrollment.objects.filter(section=section).count()
        
        context = {
            'section': section,
            'assignments': assignments,
            'profile': profile,
            'today': now.date(),
            'page_title': 'Assignments',
            'current_filter': filter_param,
            'total_assignments': total_assignments,
            'pending': pending_assignments,
            'overdue': overdue_assignments,
            'total_students': total_students,
        }
        return render(request, 'courses/teacher_assignments.html', context)
    
    context = {
        'section': section,
        'assignments': assignments,
        'profile': profile,
        'today': now.date(),
        'page_title': 'Assignments',
        'current_filter': filter_param,
        'total_assignments': total_assignments,
        'pending': pending_assignments,
        'completed': completed,
        'overdue': overdue_assignments,
        'progress_percentage': int(progress_percentage),
    }
    
    return render(request, 'courses/section_assignments.html', context)

@login_required
def assignment_detail_view(request, section_id, assignment_id):
    """Individual assignment detail view with submission info"""
    from django.utils import timezone
    from django.db.models import Avg
    
    section = get_object_or_404(Section, id=section_id)
    assignment = get_object_or_404(Assignment, id=assignment_id, section=section)
    profile = get_object_or_404(Profile, user=request.user)
    
    # Check enrollment for students
    if profile.role == 'student':
        enrollment = Enrollment.objects.filter(
            student__profile=profile,
            section=section
        ).first()
        if not enrollment:
            messages.error(request, "You are not enrolled in this section.")
            return redirect('accounts:dashboard')
    
    # Get actual submission data
    submission = None
    submission_history = []
    if profile.role == 'student':
        try:
            student = Student.objects.get(profile=profile)
            # Get the submission for this assignment
            submission = AssignmentSubmission.objects.filter(
                student=student,
                assignment=assignment
            ).first()
            
            # Get submission history (you could track versions if needed)
            if submission:
                submission_history = [{
                    'date': submission.submitted_date,
                    'action': 'submitted',
                    'user': student.profile.user.get_full_name()
                }]
        except Student.DoesNotExist:
            pass
    
    # Teacher view - show all submissions
    if profile.role in ['teacher', 'admin']:
        all_submissions = AssignmentSubmission.objects.filter(
            assignment=assignment
        ).select_related('student__profile__user').order_by('-submission_date')
        
        # Calculate statistics
        total_enrolled = Enrollment.objects.filter(section=section).count()
        submitted_count = all_submissions.count()
        graded_count = all_submissions.filter(grade__isnull=False).count()
        avg_grade = all_submissions.filter(grade__isnull=False).aggregate(Avg('grade'))['grade__avg'] or 0
        
        context = {
            'section': section,
            'assignment': assignment,
            'profile': profile,
            'page_title': assignment.title,
            'all_submissions': all_submissions,
            'total_enrolled': total_enrolled,
            'submitted_count': submitted_count,
            'graded_count': graded_count,
            'avg_grade': avg_grade,
            'now': timezone.now(),
        }
        return render(request, 'courses/teacher_assignment_detail.html', context)
    
    context = {
        'section': section,
        'assignment': assignment,
        'profile': profile,
        'page_title': assignment.title,
        'submission': submission,
        'submission_history': submission_history,
        'now': timezone.now(),
    }
    
    return render(request, 'courses/assignment_detail.html', context)

@login_required
def section_tests_view(request, section_id):
    """Course tests and quizzes view"""
    from django.utils import timezone
    from .models import Quiz, QuizAttempt
    
    section = get_object_or_404(Section, id=section_id)
    profile = get_object_or_404(Profile, user=request.user)
    
    # Check enrollment
    if profile.role == 'student':
        enrollment = Enrollment.objects.filter(
            student__profile=profile, 
            section=section
        ).first()
        if not enrollment:
            messages.error(request, "You are not enrolled in this section.")
            return redirect('accounts:dashboard')
    
    # Get all visible quizzes for this section
    quizzes = Quiz.objects.filter(
        section=section,
        is_visible=True
    ).prefetch_related('questions').order_by('created_date')
    
    # Build quiz data with attempt information for students
    quiz_data = []
    if profile.role == 'student':
        student = Student.objects.get(profile=profile)
        for quiz in quizzes:
            attempts = QuizAttempt.objects.filter(
                quiz=quiz,
                student=student,
                is_completed=True
            ).order_by('-attempt_date')
            
            total_attempts = attempts.count()
            best_attempt = attempts.order_by('-score').first()
            
            quiz_data.append({
                'quiz': quiz,
                'total_attempts': total_attempts,
                'best_score': best_attempt.score if best_attempt else 0,
                'best_attempt': best_attempt,
                'can_attempt': quiz.max_attempts == 0 or total_attempts < quiz.max_attempts,
                'is_active': quiz.is_active,
                'attempts': attempts[:5],  # Show last 5 attempts for submitted section
                'recent_attempts': attempts[:3]
            })
    else:
        # For teachers, just show quiz info without attempt data
        for quiz in quizzes:
            quiz_data.append({
                'quiz': quiz,
                'total_attempts': 0,
                'best_score': 0,
                'best_attempt': None,
                'can_attempt': False,
                'is_active': quiz.is_active,
                'attempts': [],
                'recent_attempts': []
            })
    
    context = {
        'section': section,
        'profile': profile,
        'quiz_data': quiz_data,
        'page_title': 'Tests & Quizzes',
    }
    
    return render(request, 'courses/section_tests.html', context)

@login_required
def section_gradebook_view(request, section_id):
    """Course gradebook view"""
    from django.utils import timezone
    from grades.models import Grade
    
    section = get_object_or_404(Section, id=section_id)
    profile = get_object_or_404(Profile, user=request.user)
    
    # Check enrollment
    if profile.role == 'student':
        enrollment = Enrollment.objects.filter(
            student__profile=profile, 
            section=section
        ).first()
        if not enrollment:
            messages.error(request, "You are not enrolled in this section.")
            return redirect('accounts:dashboard')
    
    # Get student grades
    grades = []
    if profile.role == 'student':
        grades = Grade.objects.filter(
            student__profile=profile,
            assignment__section=section
        ).select_related('assignment').order_by('-assignment__due_date')
    
    # Get assignments for this section
    assignments = Assignment.objects.filter(
        section=section
    ).order_by('due_date')
    
    context = {
        'section': section,
        'grades': grades,
        'assignments': assignments,
        'profile': profile,
        'page_title': 'Gradebook',
    }
    
    return render(request, 'courses/section_gradebook.html', context)

@login_required
def section_dropbox_view(request, section_id):
    """Course dropbox for file submissions view"""
    from django.utils import timezone
    from .models import AssignmentSubmission
    from accounts.models import Student
    
    section = get_object_or_404(Section, id=section_id)
    profile = get_object_or_404(Profile, user=request.user)
    
    # Check enrollment
    if profile.role == 'student':
        enrollment = Enrollment.objects.filter(
            student__profile=profile, 
            section=section
        ).first()
        if not enrollment:
            messages.error(request, "You are not enrolled in this section.")
            return redirect('accounts:dashboard')
        
        # Get the student object
        student = Student.objects.get(profile=profile)
        
        # Handle file submission
        if request.method == 'POST':
            assignment_id = request.POST.get('assignment_id')
            submitted_file = request.FILES.get('submission_file')
            
            if assignment_id and submitted_file:
                assignment = get_object_or_404(Assignment, id=assignment_id, section=section)
                
                # Check if assignment is still open
                if timezone.now() > assignment.due_date:
                    messages.warning(request, "This assignment is past due. Your submission will be marked as late.")
                
                # Get or create submission
                try:
                    submission = AssignmentSubmission.objects.get(
                        assignment=assignment,
                        student=student
                    )
                    # Update existing submission
                    submission.submitted_file = submitted_file
                    submission.save()
                    created = False
                except AssignmentSubmission.DoesNotExist:
                    # Create new submission
                    submission = AssignmentSubmission.objects.create(
                        assignment=assignment,
                        student=student,
                        submitted_file=submitted_file
                    )
                    created = True
                
                if created:
                    messages.success(request, f"Successfully submitted '{assignment.title}'!")
                else:
                    messages.success(request, f"Successfully updated your submission for '{assignment.title}'!")
                
                return redirect('courses:section_dropbox', section_id=section.id)
        
        # Get all assignments for this section
        assignments = section.assignments.filter(is_visible=True).order_by('due_date')
        
        # Get submissions for this student
        submissions = AssignmentSubmission.objects.filter(
            student=student,
            assignment__section=section
        ).select_related('assignment')
        
        # Create a dictionary of submissions by assignment ID
        submissions_dict = {sub.assignment.id: sub for sub in submissions}
        
        # Add submission info to assignments
        assignments_with_submissions = []
        for assignment in assignments:
            assignment.submission = submissions_dict.get(assignment.id)
            assignments_with_submissions.append(assignment)
        
        context = {
            'section': section,
            'profile': profile,
            'assignments': assignments_with_submissions,
            'today': timezone.now().date(),
            'now': timezone.now(),
            'page_title': 'Drop Box',
        }
        
        return render(request, 'courses/section_dropbox.html', context)
    
    # For teachers, show all submissions
    context = {
        'section': section,
        'profile': profile,
        'page_title': 'Drop Box',
    }
    
    return render(request, 'courses/section_dropbox.html', context)

@login_required
def section_chat_view(request, section_id):
    """Course chat room view"""
    from django.utils import timezone
    
    section = get_object_or_404(Section, id=section_id)
    profile = get_object_or_404(Profile, user=request.user)
    
    # Check enrollment
    if profile.role == 'student':
        enrollment = Enrollment.objects.filter(
            student__profile=profile, 
            section=section
        ).first()
        if not enrollment:
            messages.error(request, "You are not enrolled in this section.")
            return redirect('accounts:dashboard')
    
    context = {
        'section': section,
        'profile': profile,
        'page_title': 'Chat Room',
    }
    
    return render(request, 'courses/section_chat.html', context)

@login_required
def section_email_view(request, section_id):
    """Course email archive view"""
    from django.utils import timezone
    
    section = get_object_or_404(Section, id=section_id)
    profile = get_object_or_404(Profile, user=request.user)
    
    # Check enrollment
    if profile.role == 'student':
        enrollment = Enrollment.objects.filter(
            student__profile=profile, 
            section=section
        ).first()
        if not enrollment:
            messages.error(request, "You are not enrolled in this section.")
            return redirect('accounts:dashboard')
    
    context = {
        'section': section,
        'profile': profile,
        'page_title': 'Email Archive',
    }
    
    return render(request, 'courses/section_email.html', context)

@login_required
def section_roster_view(request, section_id):
    """Course roster view"""
    from django.utils import timezone
    
    section = get_object_or_404(Section, id=section_id)
    profile = get_object_or_404(Profile, user=request.user)
    
    # Check enrollment or teacher access
    if profile.role == 'student':
        enrollment = Enrollment.objects.filter(
            student__profile=profile, 
            section=section
        ).first()
        if not enrollment:
            messages.error(request, "You are not enrolled in this section.")
            return redirect('accounts:dashboard')
    
    # Get enrolled students for the roster
    enrollments = Enrollment.objects.filter(section=section).select_related('student__profile__user')
    total_students = enrollments.count()
    
    context = {
        'section': section,
        'profile': profile,
        'page_title': 'Class Roster',
        'enrollments': enrollments,
        'total_students': total_students,
    }
    
    return render(request, 'courses/section_roster.html', context)

@login_required
def section_help_view(request, section_id):
    """Course help view"""
    from django.utils import timezone
    
    section = get_object_or_404(Section, id=section_id)
    profile = get_object_or_404(Profile, user=request.user)
    
    # Check enrollment
    if profile.role == 'student':
        enrollment = Enrollment.objects.filter(
            student__profile=profile, 
            section=section
        ).first()
        if not enrollment:
            messages.error(request, "You are not enrolled in this section.")
            return redirect('accounts:dashboard')
    
    context = {
        'section': section,
        'profile': profile,
        'page_title': 'Help & Support',
    }
    
    return render(request, 'courses/section_help.html', context)

# ==================== LEGACY VIEWS ====================

@login_required
def course_materials_view(request, section_id):
    # Redirect to new resources view
    return redirect('courses:section_resources', section_id=section_id)

@login_required
def assignments_view(request, section_id):
    # Redirect to new assignments view
    return redirect('courses:section_assignments', section_id=section_id)

@login_required
def teacher_sections_view(request):
    # Get sections for the logged-in teacher
    try:
        teacher = Teacher.objects.get(profile=request.user.profile)
        sections = Section.objects.filter(teacher=teacher)
        
        # Calculate statistics for each section
        sections_data = []
        for section in sections:
            enrollments = Enrollment.objects.filter(section=section, status='enrolled')
            sections_data.append({
                'section': section,
                'enrollment_count': enrollments.count(),
                'enrollments': enrollments
            })
            
        context = {
            'teacher': teacher,
            'sections_data': sections_data,
            'total_sections': sections.count(),
            'total_students': sum(data['enrollment_count'] for data in sections_data)
        }
        
    except Teacher.DoesNotExist:
        messages.error(request, 'Teacher profile not found.')
        context = {
            'sections_data': [],
            'total_sections': 0,
            'total_students': 0
        }
    
    return render(request, 'courses/teacher_sections.html', context)

@login_required
def teacher_section_detail_view(request, section_id):
    # Get section and verify teacher access
    section = get_object_or_404(Section, id=section_id)
    
    # Verify the logged-in user is the teacher for this section
    if not hasattr(request.user, 'profile') or not hasattr(request.user.profile, 'teacher'):
        messages.error(request, 'Access denied. Teacher access required.')
        return redirect('accounts:dashboard')
    
    teacher = request.user.profile.teacher
    if section.teacher != teacher:
        messages.error(request, 'Access denied. You can only view your own sections.')
        return redirect('courses:teacher_sections')
    
    # Get enrolled students
    enrollments = Enrollment.objects.filter(section=section, status='enrolled').order_by('student__profile__user__first_name')
    
    context = {
        'section': section,
        'enrollments': enrollments,
        'teacher': teacher,
    }
    
    return render(request, 'courses/teacher_section_detail.html', context)

@login_required
def teacher_students_view(request, section_id):
    """Teacher view to manage students in a section with admin functionality"""
    section = get_object_or_404(Section, id=section_id)
    
    # Verify teacher access
    if not hasattr(request.user, 'profile') or not hasattr(request.user.profile, 'teacher'):
        messages.error(request, 'Access denied. Teacher access required.')
        return redirect('accounts:dashboard')
    
    teacher = request.user.profile.teacher
    if section.teacher != teacher:
        messages.error(request, 'Access denied. You can only view your own sections.')
        return redirect('courses:teacher_sections')
    
    # Get enrolled students with their grade data
    from grades.models import Grade
    enrollments = Enrollment.objects.filter(
        section=section, 
        status='enrolled'
    ).select_related('student__profile__user').order_by('student__profile__user__first_name')
    
    # Get grade data for each student
    students_data = []
    for enrollment in enrollments:
        # Get or create gradebook entry
        gradebook, created = GradeBook.objects.get_or_create(
            section=section,
            student=enrollment.student
        )
        if created or not gradebook.percentage:
            gradebook.calculate_totals()
        
        students_data.append({
            'enrollment': enrollment,
            'student': enrollment.student,
            'gradebook': gradebook,
        })
    
    # Calculate average performance
    total_percentage = sum(data['gradebook'].percentage for data in students_data if data['gradebook'].percentage)
    avg_performance = (total_percentage / len(students_data)) if students_data else 0
    
    context = {
        'section': section,
        'students_data': students_data,
        'enrollments': enrollments,
        'total_students': enrollments.count(),
        'avg_performance': round(avg_performance, 1),
        'teacher': teacher,
    }
    
    return render(request, 'courses/teacher_students.html', context)

@login_required
def teacher_assignments_view(request, section_id):
    """Teacher view to manage assignments with admin functionality"""
    from django.db import models
    section = get_object_or_404(Section, id=section_id)
    
    # Verify teacher access
    if not hasattr(request.user, 'profile') or not hasattr(request.user.profile, 'teacher'):
        messages.error(request, 'Access denied. Teacher access required.')
        return redirect('accounts:dashboard')
    
    teacher = request.user.profile.teacher
    if section.teacher != teacher:
        messages.error(request, 'Access denied. You can only view your own sections.')
        return redirect('courses:teacher_sections')
    
    # Get all assignments and quizzes for this section
    from courses.models import Assignment, Quiz
    from django.db import models
    
    assignments = Assignment.objects.filter(section=section).order_by('-due_date')
    quizzes = Quiz.objects.filter(section=section).order_by('-end_date')
    
    # Calculate statistics for assignments
    assignment_stats = []
    for assignment in assignments:
        submissions = assignment.submissions.all()
        total_submissions = submissions.count()
        graded_count = submissions.filter(grade__isnull=False).count()
        
        assignment_stats.append({
            'assignment': assignment,
            'total_submissions': total_submissions,
            'graded_count': graded_count,
            'pending_count': total_submissions - graded_count,
        })
    
    # Calculate statistics for quizzes
    quiz_stats = []
    for quiz in quizzes:
        attempts = quiz.attempts.filter(is_completed=True)
        total_attempts = attempts.count()
        if total_attempts > 0:
            avg_score = attempts.aggregate(models.Avg('score'))['score__avg'] or 0
        else:
            avg_score = 0
        
        quiz_stats.append({
            'quiz': quiz,
            'total_attempts': total_attempts,
            'avg_score': round(avg_score, 1),
        })
    
    context = {
        'section': section,
        'assignment_stats': assignment_stats,
        'quiz_stats': quiz_stats,
        'total_assignments': assignments.count(),
        'total_quizzes': quizzes.count(),
        'teacher': teacher,
    }
    
    return render(request, 'courses/teacher_assignments.html', context)

@login_required
def upload_material_view(request, section_id):
    # Placeholder - implement material upload
    messages.info(request, 'Material upload feature coming soon!')
    return redirect('courses:teacher_sections')


@login_required
def track_material_view(request, section_id, material_id):
    """Track when a student views a material and optionally mark as completed"""
    from django.utils import timezone
    from django.http import JsonResponse
    
    if request.method != 'POST':
        return JsonResponse({'error': 'POST method required'}, status=400)
    
    profile = get_object_or_404(Profile, user=request.user)
    
    if profile.role != 'student':
        return JsonResponse({'error': 'Student access required'}, status=403)
    
    try:
        student = Student.objects.get(profile=profile)
        material = get_object_or_404(Material, id=material_id)
        
        # Get or create MaterialView
        material_view, created = MaterialView.objects.get_or_create(
            material=material,
            student=student
        )
        
        # Update view count and last viewed if not newly created
        if not created:
            material_view.view_count += 1
            material_view.last_viewed = timezone.now()
        
        # Check if marking as completed
        mark_completed = request.POST.get('mark_completed', 'false') == 'true'
        if mark_completed and not material_view.is_completed:
            material_view.mark_completed()
        
        material_view.save()
        
        return JsonResponse({
            'success': True,
            'created': created,
            'is_completed': material_view.is_completed,
            'view_count': material_view.view_count
        })
        
    except Student.DoesNotExist:
        return JsonResponse({'error': 'Student profile not found'}, status=404)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


@login_required
def track_lesson_view(request, section_id, lesson_id):
    """Track when a student views a lesson and optionally mark as completed"""
    from django.utils import timezone
    from django.http import JsonResponse
    
    if request.method != 'POST':
        return JsonResponse({'error': 'POST method required'}, status=400)
    
    profile = get_object_or_404(Profile, user=request.user)
    
    if profile.role != 'student':
        return JsonResponse({'error': 'Student access required'}, status=403)
    
    try:
        student = Student.objects.get(profile=profile)
        lesson = get_object_or_404(Lesson, id=lesson_id)
        
        # Get or create LessonView
        lesson_view, created = LessonView.objects.get_or_create(
            lesson=lesson,
            student=student
        )
        
        # Update view count and last viewed if not newly created
        if not created:
            lesson_view.view_count += 1
            lesson_view.last_viewed = timezone.now()
        
        # Check if marking as completed
        mark_completed = request.POST.get('mark_completed', 'false') == 'true'
        if mark_completed and not lesson_view.is_completed:
            lesson_view.mark_completed()
        
        lesson_view.save()
        
        return JsonResponse({
            'success': True,
            'created': created,
            'is_completed': lesson_view.is_completed,
            'view_count': lesson_view.view_count
        })
        
    except Student.DoesNotExist:
        return JsonResponse({'error': 'Student profile not found'}, status=404)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)

@login_required
def create_assignment_view(request, section_id):
    """Create new assignment (teacher only)"""
    section = get_object_or_404(Section, id=section_id)
    
    # Verify teacher access
    if not hasattr(request.user, 'profile') or not hasattr(request.user.profile, 'teacher'):
        messages.error(request, 'Access denied. Teacher access required.')
        return redirect('accounts:dashboard')
    
    teacher = request.user.profile.teacher
    if section.teacher != teacher:
        messages.error(request, 'Access denied.')
        return redirect('courses:teacher_sections')
    
    if request.method == 'POST':
        title = request.POST.get('title')
        description = request.POST.get('description')
        due_date = request.POST.get('due_date')
        max_points = request.POST.get('max_points', 100)
        file = request.FILES.get('file')
        
        try:
            assignment = Assignment.objects.create(
                section=section,
                title=title,
                description=description,
                due_date=due_date,
                max_points=int(max_points),
                file=file
            )
            messages.success(request, f'Assignment "{title}" created successfully.')
            return redirect('courses:teacher_assignments', section_id=section_id)
        except Exception as e:
            messages.error(request, f'Error creating assignment: {str(e)}')
    
    return render(request, 'courses/create_assignment.html', {'section': section})

@login_required
def edit_assignment_view(request, section_id, assignment_id):
    """Edit existing assignment (teacher only)"""
    section = get_object_or_404(Section, id=section_id)
    assignment = get_object_or_404(Assignment, id=assignment_id, section=section)
    
    # Verify teacher access
    if not hasattr(request.user, 'profile') or not hasattr(request.user.profile, 'teacher'):
        messages.error(request, 'Access denied. Teacher access required.')
        return redirect('accounts:dashboard')
    
    teacher = request.user.profile.teacher
    if section.teacher != teacher:
        messages.error(request, 'Access denied.')
        return redirect('courses:teacher_sections')
    
    if request.method == 'POST':
        assignment.title = request.POST.get('title')
        assignment.description = request.POST.get('description')
        assignment.due_date = request.POST.get('due_date')
        assignment.max_points = int(request.POST.get('max_points', 100))
        
        try:
            assignment.save()
            messages.success(request, f'Assignment "{assignment.title}" updated successfully.')
            return redirect('courses:teacher_assignments', section_id=section_id)
        except Exception as e:
            messages.error(request, f'Error updating assignment: {str(e)}')
    
    context = {
        'section': section,
        'assignment': assignment,
    }
    return render(request, 'courses/edit_assignment.html', context)

@login_required
@require_POST
def delete_assignment_view(request, section_id, assignment_id):
    """Delete assignment (teacher only)"""
    section = get_object_or_404(Section, id=section_id)
    assignment = get_object_or_404(Assignment, id=assignment_id, section=section)
    
    # Verify teacher access
    if not hasattr(request.user, 'profile') or not hasattr(request.user.profile, 'teacher'):
        return JsonResponse({'success': False, 'error': 'Access denied'})
    
    teacher = request.user.profile.teacher
    if section.teacher != teacher:
        return JsonResponse({'success': False, 'error': 'Access denied'})
    
    try:
        title = assignment.title
        assignment.delete()
        return JsonResponse({'success': True, 'message': f'Assignment "{title}" deleted successfully.'})
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)})

@login_required
def assignment_submissions_view(request, section_id, assignment_id):
    """View and grade assignment submissions (teacher only)"""
    section = get_object_or_404(Section, id=section_id)
    assignment = get_object_or_404(Assignment, id=assignment_id, section=section)
    
    # Verify teacher access
    if not hasattr(request.user, 'profile') or not hasattr(request.user.profile, 'teacher'):
        messages.error(request, 'Access denied. Teacher access required.')
        return redirect('accounts:dashboard')
    
    teacher = request.user.profile.teacher
    if section.teacher != teacher:
        messages.error(request, 'Access denied.')
        return redirect('courses:teacher_sections')
    
    # Get all submissions for this assignment
    submissions = AssignmentSubmission.objects.filter(
        assignment=assignment
    ).select_related('student__profile__user').order_by('-submitted_date')
    
    # Get total enrolled students for comparison
    total_enrolled = Enrollment.objects.filter(section=section, status='enrolled').count()
    
    context = {
        'section': section,
        'assignment': assignment,
        'submissions': submissions,
        'total_submissions': submissions.count(),
        'total_enrolled': total_enrolled,
        'graded_count': submissions.filter(grade__isnull=False).count(),
        'pending_count': submissions.filter(grade__isnull=True).count(),
    }
    return render(request, 'courses/assignment_submissions.html', context)

@login_required
@require_POST
def grade_submission_view(request, section_id, assignment_id, submission_id):
    """Grade a specific assignment submission (teacher only)"""
    section = get_object_or_404(Section, id=section_id)
    assignment = get_object_or_404(Assignment, id=assignment_id, section=section)
    submission = get_object_or_404(AssignmentSubmission, id=submission_id, assignment=assignment)
    
    # Verify teacher access
    if not hasattr(request.user, 'profile') or not hasattr(request.user.profile, 'teacher'):
        return JsonResponse({'success': False, 'error': 'Access denied'})
    
    teacher = request.user.profile.teacher
    if section.teacher != teacher:
        return JsonResponse({'success': False, 'error': 'Access denied'})
    
    try:
        from django.utils import timezone
        
        grade_value = float(request.POST.get('grade', 0))
        feedback = request.POST.get('feedback', '')
        
        # Validate grade
        if grade_value < 0 or grade_value > assignment.max_points:
            return JsonResponse({
                'success': False, 
                'error': f'Grade must be between 0 and {assignment.max_points}'
            })
        
        submission.grade = grade_value
        submission.feedback = feedback
        submission.save()
        
        # Calculate percentage
        percentage = (grade_value / assignment.max_points * 100) if assignment.max_points > 0 else 0
        
        # Recalculate student's gradebook
        gradebook, created = GradeBook.objects.get_or_create(
            section=section,
            student=submission.student
        )
        gradebook.calculate_totals()
        
        return JsonResponse({
            'success': True,
            'message': f'Submission graded successfully.',
            'grade': grade_value,
            'percentage': round(percentage, 1)
        })
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)})

@login_required
def create_quiz_view(request, section_id):
    """Create new quiz (teacher only)"""
    section = get_object_or_404(Section, id=section_id)
    
    # Verify teacher access
    if not hasattr(request.user, 'profile') or not hasattr(request.user.profile, 'teacher'):
        messages.error(request, 'Access denied. Teacher access required.')
        return redirect('accounts:dashboard')
    
    teacher = request.user.profile.teacher
    if section.teacher != teacher:
        messages.error(request, 'Access denied.')
        return redirect('courses:teacher_sections')
    
    if request.method == 'POST':
        title = request.POST.get('title')
        description = request.POST.get('description')
        start_date = request.POST.get('start_date') or None
        end_date = request.POST.get('end_date') or None
        duration_minutes = request.POST.get('duration_minutes')
        max_attempts = request.POST.get('max_attempts', 1)
        passing_score = request.POST.get('passing_score', 50)
        
        try:
            quiz = Quiz.objects.create(
                section=section,
                title=title,
                description=description,
                start_date=start_date,
                end_date=end_date,
                time_limit=int(duration_minutes) if duration_minutes else None,
                max_attempts=int(max_attempts),
                passing_score=float(passing_score),
                is_visible=True,
                allow_backtrack=True
            )
            messages.success(request, f'Quiz "{title}" created successfully.')
            return redirect('courses:edit_quiz', section_id=section_id, quiz_id=quiz.id)
        except Exception as e:
            messages.error(request, f'Error creating quiz: {str(e)}')
    
    return render(request, 'courses/create_quiz.html', {'section': section})

@login_required
def edit_quiz_view(request, section_id, quiz_id):
    """Edit quiz and manage questions (teacher only)"""
    section = get_object_or_404(Section, id=section_id)
    quiz = get_object_or_404(Quiz, id=quiz_id, section=section)
    
    # Verify teacher access
    if not hasattr(request.user, 'profile') or not hasattr(request.user.profile, 'teacher'):
        messages.error(request, 'Access denied. Teacher access required.')
        return redirect('accounts:dashboard')
    
    teacher = request.user.profile.teacher
    if section.teacher != teacher:
        messages.error(request, 'Access denied.')
        return redirect('courses:teacher_sections')
    
    if request.method == 'POST':
        action = request.POST.get('action')
        
        if action == 'update_quiz':
            quiz.title = request.POST.get('title')
            quiz.description = request.POST.get('description')
            quiz.start_date = request.POST.get('start_date') or None
            quiz.end_date = request.POST.get('end_date') or None
            duration_minutes = request.POST.get('duration_minutes')
            quiz.time_limit = int(duration_minutes) if duration_minutes else None
            quiz.max_attempts = int(request.POST.get('max_attempts', 1))
            quiz.passing_score = float(request.POST.get('passing_score', 50))
            
            # Handle checkbox settings - default to True if not in POST (means unchecked)
            # When form is submitted, unchecked boxes don't send any value
            quiz.is_visible = request.POST.get('is_visible', 'on') == 'on'
            quiz.show_correct_answers = request.POST.get('show_correct_answers', 'on') == 'on'
            quiz.randomize_questions = request.POST.get('randomize_questions', 'off') == 'on'
            quiz.allow_backtrack = request.POST.get('allow_backtrack', 'on') == 'on'
            
            try:
                quiz.save()
                messages.success(request, f'Quiz "{quiz.title}" updated successfully.')
            except Exception as e:
                messages.error(request, f'Error updating quiz: {str(e)}')
        
        elif action == 'add_question':
            question_text = request.POST.get('question_text')
            question_type = request.POST.get('question_type', 'multiple_choice')
            points = request.POST.get('points', 1)
            
            try:
                # Get next order number
                last_question = quiz.questions.order_by('-order').first()
                next_order = (last_question.order + 1) if last_question else 1
                
                question = QuizQuestion.objects.create(
                    quiz=quiz,
                    question_text=question_text,
                    question_type=question_type,
                    points=float(points),
                    order=next_order
                )
                
                # Handle question type specific data
                if question_type == 'multiple_choice':
                    # Add choices for multiple choice
                    choices_text = request.POST.getlist('choice_text[]')
                    correct_choices = request.POST.getlist('correct_choice[]')
                    
                    for idx, choice_text in enumerate(choices_text):
                        if choice_text.strip():  # Only add non-empty choices
                            QuizChoice.objects.create(
                                question=question,
                                choice_text=choice_text.strip(),
                                is_correct=str(idx) in correct_choices,
                                order=idx + 1
                            )
                
                elif question_type == 'true_false':
                    # Add True/False choices
                    correct_answer = request.POST.get('true_false_answer')
                    QuizChoice.objects.create(
                        question=question,
                        choice_text='True',
                        is_correct=(correct_answer == 'True'),
                        order=1
                    )
                    QuizChoice.objects.create(
                        question=question,
                        choice_text='False',
                        is_correct=(correct_answer == 'False'),
                        order=2
                    )
                
                elif question_type == 'fill_in_blank':
                    # Save correct answer for fill in the blank
                    correct_answer = request.POST.get('correct_answer')
                    case_sensitive = request.POST.get('case_sensitive') == 'on'
                    question.correct_answer = correct_answer
                    question.case_sensitive = case_sensitive
                    question.save()
                
                messages.success(request, 'Question added successfully.')
            except Exception as e:
                messages.error(request, f'Error adding question: {str(e)}')
        
        elif action == 'delete_question':
            question_id = request.POST.get('question_id')
            try:
                question = QuizQuestion.objects.get(id=question_id, quiz=quiz)
                question.delete()
                messages.success(request, 'Question deleted successfully.')
            except Exception as e:
                messages.error(request, f'Error deleting question: {str(e)}')
    
    # Get all questions for this quiz
    questions = quiz.questions.all().order_by('order')
    
    context = {
        'section': section,
        'quiz': quiz,
        'questions': questions,
        'total_points': sum(q.points for q in questions),
    }
    return render(request, 'courses/edit_quiz.html', context)

@login_required
@require_POST
def delete_quiz_view(request, section_id, quiz_id):
    """Delete quiz (teacher only)"""
    section = get_object_or_404(Section, id=section_id)
    quiz = get_object_or_404(Quiz, id=quiz_id, section=section)
    
    # Verify teacher access
    if not hasattr(request.user, 'profile') or not hasattr(request.user.profile, 'teacher'):
        return JsonResponse({'success': False, 'error': 'Access denied'})
    
    teacher = request.user.profile.teacher
    if section.teacher != teacher:
        return JsonResponse({'success': False, 'error': 'Access denied'})
    
    try:
        title = quiz.title
        quiz.delete()
        return JsonResponse({'success': True, 'message': f'Quiz "{title}" deleted successfully.'})
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)})

@login_required
def quiz_attempts_view(request, section_id, quiz_id):
    """View all quiz attempts (teacher only)"""
    section = get_object_or_404(Section, id=section_id)
    quiz = get_object_or_404(Quiz, id=quiz_id, section=section)
    
    # Verify teacher access
    if not hasattr(request.user, 'profile') or not hasattr(request.user.profile, 'teacher'):
        messages.error(request, 'Access denied. Teacher access required.')
        return redirect('accounts:dashboard')
    
    teacher = request.user.profile.teacher
    if section.teacher != teacher:
        messages.error(request, 'Access denied.')
        return redirect('courses:teacher_sections')
    
    # Get all attempts for this quiz
    attempts = QuizAttempt.objects.filter(
        quiz=quiz,
        is_completed=True
    ).select_related('student__profile__user').order_by('-submitted_at')
    
    # Calculate statistics
    if attempts.exists():
        from django.db.models import Avg, Max, Min
        stats = attempts.aggregate(
            avg_score=Avg('percentage'),
            max_score=Max('percentage'),
            min_score=Min('percentage')
        )
    else:
        stats = {'avg_score': 0, 'max_score': 0, 'min_score': 0}
    
    context = {
        'section': section,
        'quiz': quiz,
        'attempts': attempts,
        'total_attempts': attempts.count(),
        'stats': stats,
    }
    return render(request, 'courses/quiz_attempts.html', context)

@login_required
def manage_courses_view(request):
    # Placeholder - implement course management
    return render(request, 'courses/manage_courses.html', {})

@login_required
def create_course_view(request):
    # Placeholder - implement course creation
    messages.info(request, 'Course creation feature coming soon!')
    return redirect('courses:manage_courses')

@login_required
def create_section_view(request):
    # Placeholder - implement section creation
    messages.info(request, 'Section creation feature coming soon!')
    return redirect('courses:manage_courses')

@login_required
def section_tests_view(request, section_id):
    """Display available quizzes and submitted assessments"""
    section = get_object_or_404(Section, id=section_id)
    enrollment = get_object_or_404(Enrollment, section=section, student=request.user.profile.student)
    
    # Get all quizzes for this section
    quizzes = Quiz.objects.filter(section=section, is_visible=True).order_by('start_date')
    
    # Attach quiz information for each quiz
    quiz_data = []
    for quiz in quizzes:
        # Get all attempts by this student for this quiz
        attempts = QuizAttempt.objects.filter(
            quiz=quiz, 
            student=request.user.profile.student
        ).order_by('-submitted_at')
        
        # Get best attempt (highest score)
        best_attempt = attempts.filter(is_completed=True).order_by('-percentage').first()
        
        quiz_info = {
            'quiz': quiz,
            'is_active': quiz.is_active,
            'total_attempts': attempts.filter(is_completed=True).count(),
            'max_attempts': quiz.max_attempts,
            'can_attempt': quiz.is_active and (
                quiz.max_attempts == 0 or 
                attempts.filter(is_completed=True).count() < quiz.max_attempts
            ),
            'best_attempt': best_attempt,
            'attempts': attempts.filter(is_completed=True),
        }
        quiz_data.append(quiz_info)
    
    context = {
        'section': section,
        'enrollment': enrollment,
        'quiz_data': quiz_data,
    }
    
    return render(request, 'courses/section_tests.html', context)

@login_required
def take_quiz_view(request, section_id, quiz_id):
    """View for students to take a quiz"""
    from django.utils import timezone
    
    section = get_object_or_404(Section, id=section_id)
    quiz = get_object_or_404(Quiz, id=quiz_id, section=section)
    enrollment = get_object_or_404(Enrollment, section=section, student=request.user.profile.student)
    
    # Check if quiz is available
    if not quiz.is_visible or not quiz.is_active:
        messages.error(request, 'This quiz is not currently available.')
        return redirect('courses:section_tests', section_id=section_id)
    
    # Check attempts limit
    completed_attempts = QuizAttempt.objects.filter(
        quiz=quiz,
        student=request.user.profile.student,
        is_completed=True
    ).count()
    
    if quiz.max_attempts > 0 and completed_attempts >= quiz.max_attempts:
        messages.error(request, f'You have used all {quiz.max_attempts} attempts for this quiz.')
        return redirect('courses:section_tests', section_id=section_id)
    
    # Get or create quiz attempt
    attempt, created = QuizAttempt.objects.get_or_create(
        quiz=quiz,
        student=request.user.profile.student,
        attempt_number=completed_attempts + 1,
        defaults={'started_at': timezone.now()}
    )
    
    if request.method == 'POST':
        # Process quiz submission
        attempt.submitted_at = timezone.now()
        attempt.is_completed = True
        
        if attempt.started_at:
            attempt.time_taken = attempt.submitted_at - attempt.started_at
        
        # Save answers
        questions = quiz.questions.all().order_by('order')
        for question in questions:
            answer_key = f'question_{question.id}'
            
            if question.question_type == 'fill_in_blank':
                # Handle fill in the blank
                text_answer = request.POST.get(answer_key, '').strip()
                QuizAnswer.objects.create(
                    attempt=attempt,
                    question=question,
                    text_answer=text_answer
                )
            else:
                # Handle multiple choice and true/false
                choice_id = request.POST.get(answer_key)
                if choice_id:
                    try:
                        selected_choice = QuizChoice.objects.get(id=choice_id, question=question)
                        QuizAnswer.objects.create(
                            attempt=attempt,
                            question=question,
                            selected_choice=selected_choice
                        )
                    except QuizChoice.DoesNotExist:
                        pass
        
        # Calculate score
        attempt.calculate_score()
        attempt.save()
        
        messages.success(request, f'Quiz submitted! Your score: {attempt.score}/{quiz.total_points} ({attempt.percentage:.1f}%)')
        return redirect('courses:section_tests', section_id=section_id)
    
    # GET request - show quiz questions
    questions = quiz.questions.all().order_by('order')
    
    context = {
        'section': section,
        'quiz': quiz,
        'attempt': attempt,
        'questions': questions,
        'enrollment': enrollment,
    }
    
    return render(request, 'courses/take_quiz.html', context)

@login_required
def quiz_feedback_view(request, section_id, attempt_id):
    """View for students to see their quiz results and feedback"""
    section = get_object_or_404(Section, id=section_id)
    attempt = get_object_or_404(QuizAttempt, id=attempt_id, student=request.user.profile.student)
    quiz = attempt.quiz
    
    # Check if feedback is allowed
    if not quiz.show_correct_answers:
        messages.error(request, 'Feedback is not available for this quiz.')
        return redirect('courses:section_tests', section_id=section_id)
    
    # Get all answers with their questions
    answers = attempt.answers.select_related('question', 'selected_choice').order_by('question__order')
    
    # Build feedback data
    feedback_data = []
    for answer in answers:
        question = answer.question
        
        if question.question_type == 'fill_in_blank':
            # Fill in the blank feedback
            correct_answers = question.correct_answer.split(';')
            feedback_data.append({
                'question': question,
                'student_answer': answer.text_answer,
                'correct_answer': question.correct_answer,
                'is_correct': answer.is_correct,
                'question_type': 'fill_in_blank',
            })
        else:
            # Multiple choice or true/false feedback
            correct_choices = question.choices.filter(is_correct=True)
            correct_choice = correct_choices.first() if correct_choices.exists() else None
            feedback_data.append({
                'question': question,
                'student_choice': answer.selected_choice,
                'correct_choices': correct_choices,
                'correct_choice': correct_choice,
                'all_choices': question.choices.all(),
                'is_correct': answer.is_correct,
                'question_type': question.question_type,
            })
    
    context = {
        'section': section,
        'quiz': quiz,
        'attempt': attempt,
        'feedback_data': feedback_data,
    }
    
    return render(request, 'courses/quiz_feedback.html', context)

@login_required
def teacher_analytics_view(request, section_id):
    """Analytics view for teachers to see class performance"""
    section = get_object_or_404(Section, id=section_id)
    
    # Only teachers can view analytics for their sections
    if not (request.user.profile.role == UserRole.TEACHER and section.teacher.profile.user == request.user):
        messages.error(request, 'Access denied.')
        return redirect('accounts:dashboard')
    
    messages.success(request, f'Analytics for {section.course.code} - Section {section.section_number}')
    return redirect('courses:teacher_section_detail', section_id=section_id)

@login_required
def teacher_section_settings_view(request, section_id):
    """Settings view for teachers to manage section preferences"""
    section = get_object_or_404(Section, id=section_id)
    
    # Only teachers can view settings for their sections
    if not (request.user.profile.role == UserRole.TEACHER and section.teacher.profile.user == request.user):
        messages.error(request, 'Access denied.')
        return redirect('accounts:dashboard')
    
    messages.success(request, f'Settings for {section.course.code} - Section {section.section_number}')
    return redirect('courses:teacher_section_detail', section_id=section_id)


# ==================== GRADEBOOK VIEWS ====================

@login_required
def gradebook_view(request, section_id):
    """View gradebook for a section - accessible by both teachers and students"""
    section = get_object_or_404(Section, id=section_id)
    profile = get_object_or_404(Profile, user=request.user)
    
    # Students can only view their own grades
    if profile.role == 'student':
        student = get_object_or_404(Student, profile=profile)
        
        # Check if student is enrolled in this section
        enrollment = Enrollment.objects.filter(student=student, section=section).first()
        if not enrollment:
            messages.error(request, 'You are not enrolled in this section.')
            return redirect('accounts:dashboard')
        
        # Get or create gradebook entry
        gradebook_entry, created = GradeBook.objects.get_or_create(
            section=section,
            student=student
        )
        
        # Recalculate grades
        gradebook_entry.calculate_totals()
        
        # Get detailed grade breakdown
        assignments = AssignmentSubmission.objects.filter(
            student=student,
            assignment__section=section
        ).select_related('assignment').order_by('assignment__due_date')
        
        # Get quiz attempts (best per quiz)
        from django.db.models import Max
        quiz_ids = QuizAttempt.objects.filter(
            student=student,
            quiz__section=section,
            is_completed=True
        ).values_list('quiz_id', flat=True).distinct()
        
        quiz_attempts = []
        for quiz_id in quiz_ids:
            best_attempt = QuizAttempt.objects.filter(
                student=student,
                quiz_id=quiz_id,
                is_completed=True
            ).order_by('-score').first()
            if best_attempt:
                quiz_attempts.append(best_attempt)
        
        # Calculate class statistics for each assignment
        assignment_stats = []
        for submission in assignments:
            assignment = submission.assignment
            all_submissions = AssignmentSubmission.objects.filter(
                assignment=assignment
            ).exclude(grade__isnull=True)
            
            if all_submissions.exists():
                grades = [s.grade for s in all_submissions]
                class_avg = sum(grades) / len(grades)
                class_high = max(grades)
                class_low = min(grades)
                
                # Calculate distribution
                distribution = {
                    'excellent': len([g for g in grades if (g/assignment.max_points*100) >= 90]),
                    'good': len([g for g in grades if 75 <= (g/assignment.max_points*100) < 90]),
                    'fair': len([g for g in grades if 60 <= (g/assignment.max_points*100) < 75]),
                    'poor': len([g for g in grades if (g/assignment.max_points*100) < 60]),
                }
            else:
                class_avg = class_high = class_low = 0
                distribution = {'excellent': 0, 'good': 0, 'fair': 0, 'poor': 0}
            
            assignment_stats.append({
                'submission': submission,
                'class_avg': round(class_avg, 2),
                'class_high': class_high,
                'class_low': class_low,
                'distribution': distribution,
                'total_submissions': all_submissions.count()
            })
        
        # Calculate class statistics for each quiz
        quiz_stats = []
        for attempt in quiz_attempts:
            quiz = attempt.quiz
            all_attempts = QuizAttempt.objects.filter(
                quiz=quiz,
                is_completed=True
            ).values('student').annotate(best_score=Max('score'))
            
            if all_attempts:
                scores = [a['best_score'] for a in all_attempts]
                class_avg = sum(scores) / len(scores)
                class_high = max(scores)
                class_low = min(scores)
                
                # Calculate distribution
                distribution = {
                    'excellent': len([s for s in scores if (s/quiz.total_points*100) >= 90]),
                    'good': len([s for s in scores if 75 <= (s/quiz.total_points*100) < 90]),
                    'fair': len([s for s in scores if 60 <= (s/quiz.total_points*100) < 75]),
                    'poor': len([s for s in scores if (s/quiz.total_points*100) < 60]),
                }
            else:
                class_avg = class_high = class_low = 0
                distribution = {'excellent': 0, 'good': 0, 'fair': 0, 'poor': 0}
            
            quiz_stats.append({
                'attempt': attempt,
                'class_avg': round(class_avg, 2),
                'class_high': class_high,
                'class_low': class_low,
                'distribution': distribution,
                'total_attempts': len(all_attempts)
            })
        
        # Get student's other enrollments for pinned section
        student_enrollments = Enrollment.objects.filter(
            student=student
        ).select_related('section__course', 'section__semester').order_by('-section__semester__start_date')[:5]
        
        context = {
            'section': section,
            'gradebook': gradebook_entry,
            'assignment_stats': assignment_stats,
            'quiz_stats': quiz_stats,
            'is_student': True,
            'profile': profile,
            'student_enrollments': student_enrollments,
        }
        
        return render(request, 'courses/student_gradebook.html', context)
    
    # Teachers can view all students' grades
    elif profile.role == 'teacher':
        # Verify teacher owns this section
        if section.teacher.profile != profile:
            messages.error(request, 'You do not have permission to view this gradebook.')
            return redirect('accounts:dashboard')
        
        # Get filter parameters
        filter_type = request.GET.get('filter', 'all')  # all, assignments, quizzes, exams
        sort_by = request.GET.get('sort', 'name')  # name, grade, percentage
        
        # Get all enrolled students
        enrollments = Enrollment.objects.filter(
            section=section,
            status='enrolled'
        ).select_related('student__profile__user')
        
        # Get or create gradebook entries for all students
        gradebook_entries = []
        for enrollment in enrollments:
            entry, created = GradeBook.objects.get_or_create(
                section=section,
                student=enrollment.student
            )
            # Recalculate to ensure up-to-date grades
            entry.calculate_totals()
            gradebook_entries.append(entry)
        
        # Apply sorting
        if sort_by == 'grade':
            gradebook_entries.sort(key=lambda x: x.letter_grade)
        elif sort_by == 'percentage':
            gradebook_entries.sort(key=lambda x: x.percentage, reverse=True)
        else:  # name
            gradebook_entries.sort(key=lambda x: x.student.profile.user.get_full_name())
        
        # Calculate class statistics
        if gradebook_entries:
            percentages = [float(entry.percentage) for entry in gradebook_entries]
            class_avg = sum(percentages) / len(percentages)
            class_median = sorted(percentages)[len(percentages) // 2]
            class_high = max(percentages)
            class_low = min(percentages)
            
            # Calculate grade distribution
            grade_distribution = {
                'A': len([e for e in gradebook_entries if e.letter_grade in ['A', 'A-']]),
                'B': len([e for e in gradebook_entries if e.letter_grade in ['B+', 'B', 'B-']]),
                'C': len([e for e in gradebook_entries if e.letter_grade in ['C+', 'C', 'C-']]),
                'D': len([e for e in gradebook_entries if e.letter_grade in ['D+', 'D', 'D-']]),
                'F': len([e for e in gradebook_entries if e.letter_grade == 'F']),
            }
        else:
            class_avg = class_median = class_high = class_low = 0
            grade_distribution = {'A': 0, 'B': 0, 'C': 0, 'D': 0, 'F': 0}
        
        context = {
            'section': section,
            'gradebook_entries': gradebook_entries,
            'class_avg': round(class_avg, 2),
            'class_median': round(class_median, 2),
            'class_high': round(class_high, 2),
            'class_low': round(class_low, 2),
            'grade_distribution': grade_distribution,
            'filter_type': filter_type,
            'sort_by': sort_by,
            'is_student': False,
            'profile': profile,
        }
        
        return render(request, 'courses/teacher_gradebook.html', context)
    
    else:
        messages.error(request, 'Access denied.')
        return redirect('accounts:dashboard')


@login_required
def student_grade_detail_view(request, section_id, student_id):
    """Detailed grade view for a specific student (teacher only)"""
    section = get_object_or_404(Section, id=section_id)
    student = get_object_or_404(Student, id=student_id)
    profile = get_object_or_404(Profile, user=request.user)
    
    # Only teachers can view this
    if profile.role != 'teacher' or section.teacher.profile != profile:
        messages.error(request, 'You do not have permission to view this page.')
        return redirect('accounts:dashboard')
    
    # Get or create gradebook entry
    gradebook_entry, created = GradeBook.objects.get_or_create(
        section=section,
        student=student
    )
    gradebook_entry.calculate_totals()
    
    # Get grade components with student's grades
    from grades.models import GradeComponent, Grade
    components_data = []
    grade_components = GradeComponent.objects.filter(section=section).order_by('name')
    
    for component in grade_components:
        try:
            grade = Grade.objects.get(
                student=student,
                section=section,
                component=component
            )
            points_earned = grade.points_earned
            percentage = (points_earned / component.max_points * 100) if component.max_points > 0 else 0
            comments = grade.comments
        except Grade.DoesNotExist:
            points_earned = None
            percentage = 0
            comments = ""
        
        components_data.append({
            'component': component,
            'points_earned': points_earned,
            'percentage': percentage,
            'comments': comments,
            'is_graded': points_earned is not None
        })
    
    # Get all assignments with submissions
    assignments = []
    for assignment in Assignment.objects.filter(section=section).order_by('due_date'):
        submission = AssignmentSubmission.objects.filter(
            assignment=assignment,
            student=student
        ).first()
        assignments.append({
            'assignment': assignment,
            'submission': submission,
            'grade': submission.grade if submission else None,
            'percentage': (submission.grade / assignment.max_points * 100) if submission and submission.grade else 0
        })
    
    # Get all quiz attempts
    from django.db.models import Max
    quiz_attempts = []
    for quiz in Quiz.objects.filter(section=section).order_by('title'):
        attempts = QuizAttempt.objects.filter(
            quiz=quiz,
            student=student,
            is_completed=True
        ).order_by('-score')
        
        best_attempt = attempts.first()
        all_attempts = list(attempts)
        
        quiz_attempts.append({
            'quiz': quiz,
            'best_attempt': best_attempt,
            'all_attempts': all_attempts,
            'attempts_count': len(all_attempts)
        })
    
    context = {
        'section': section,
        'student': student,
        'gradebook': gradebook_entry,
        'components_data': components_data,
        'assignments': assignments,
        'quiz_attempts': quiz_attempts,
        'profile': profile,
    }
    
    return render(request, 'courses/student_grade_detail.html', context)

@login_required
def add_or_update_grade_view(request, section_id, student_id):
    """Add or update a grade for a student in a specific component"""
    if request.method != 'POST':
        return JsonResponse({'success': False, 'error': 'Invalid request method'}, status=400)
    
    section = get_object_or_404(Section, id=section_id)
    student = get_object_or_404(Student, id=student_id)
    profile = get_object_or_404(Profile, user=request.user)
    
    # Only teachers can add/update grades
    if profile.role != 'teacher' or section.teacher.profile != profile:
        return JsonResponse({'success': False, 'error': 'Permission denied'}, status=403)
    
    from grades.models import GradeComponent, Grade
    
    component_id = request.POST.get('component_id')
    points_earned = request.POST.get('points_earned')
    comments = request.POST.get('comments', '')
    
    if not component_id or points_earned is None:
        return JsonResponse({'success': False, 'error': 'Missing required fields'}, status=400)
    
    try:
        component = GradeComponent.objects.get(id=component_id, section=section)
        points_earned = float(points_earned)
        
        if points_earned < 0 or points_earned > component.max_points:
            return JsonResponse({
                'success': False,
                'error': f'Points must be between 0 and {component.max_points}'
            }, status=400)
        
        # Create or update the grade
        grade, created = Grade.objects.update_or_create(
            student=student,
            section=section,
            component=component,
            defaults={
                'points_earned': points_earned,
                'comments': comments
            }
        )
        
        # Recalculate gradebook
        gradebook = GradeBook.objects.get_or_create(section=section, student=student)[0]
        gradebook.calculate_totals()
        
        return JsonResponse({
            'success': True,
            'grade_id': grade.id,
            'percentage': grade.percentage,
            'message': 'Grade saved successfully'
        })
    
    except GradeComponent.DoesNotExist:
        return JsonResponse({'success': False, 'error': 'Component not found'}, status=404)
    except ValueError:
        return JsonResponse({'success': False, 'error': 'Invalid points value'}, status=400)
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)
