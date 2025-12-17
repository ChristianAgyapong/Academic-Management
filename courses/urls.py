from django.urls import path
from . import views

app_name = 'courses'

urlpatterns = [
    path('', views.course_list_view, name='course_list'),
    path('enroll/<int:section_id>/', views.enroll_course_view, name='enroll_course'),
    path('my-courses/', views.my_courses_view, name='my_courses'),
    path('section/<int:section_id>/', views.section_detail_view, name='section_detail'),
    
    # Course section-specific URLs
    path('section/<int:section_id>/overview/', views.section_overview_view, name='section_overview'),
    path('section/<int:section_id>/syllabus/', views.section_syllabus_view, name='section_syllabus'),
    path('section/<int:section_id>/lessons/', views.section_lessons_view, name='section_lessons'),
    path('section/<int:section_id>/lesson/<int:lesson_id>/track/', views.track_lesson_view, name='track_lesson'),
    path('section/<int:section_id>/calendar/', views.section_calendar_view, name='section_calendar'),
    path('section/<int:section_id>/announcements/', views.section_announcements_view, name='section_announcements'),
    path('section/<int:section_id>/resources/', views.section_resources_view, name='section_resources'),
    path('section/<int:section_id>/material/<int:material_id>/track/', views.track_material_view, name='track_material'),
    path('section/<int:section_id>/discussions/', views.section_discussions_view, name='section_discussions'),
    path('section/<int:section_id>/assignments/', views.section_assignments_view, name='section_assignments'),
    path('section/<int:section_id>/assignment/<int:assignment_id>/', views.assignment_detail_view, name='assignment_detail'),
    path('section/<int:section_id>/tests/', views.section_tests_view, name='section_tests'),
    path('section/<int:section_id>/quiz/<int:quiz_id>/take/', views.take_quiz_view, name='take_quiz'),
    path('section/<int:section_id>/attempt/<int:attempt_id>/feedback/', views.quiz_feedback_view, name='quiz_feedback'),
    path('section/<int:section_id>/gradebook/', views.gradebook_view, name='gradebook'),
    path('section/<int:section_id>/student/<int:student_id>/grades/', views.student_grade_detail_view, name='student_grade_detail'),
    path('section/<int:section_id>/student/<int:student_id>/add-grade/', views.add_or_update_grade_view, name='add_or_update_grade'),
    path('section/<int:section_id>/dropbox/', views.section_dropbox_view, name='section_dropbox'),
    path('section/<int:section_id>/chat/', views.section_chat_view, name='section_chat'),
    path('section/<int:section_id>/email/', views.section_email_view, name='section_email'),
    path('section/<int:section_id>/roster/', views.section_roster_view, name='section_roster'),
    path('section/<int:section_id>/help/', views.section_help_view, name='section_help'),
    
    # Legacy URLs for backward compatibility
    path('section/<int:section_id>/materials/', views.course_materials_view, name='course_materials'),
    path('section/<int:section_id>/assignments/', views.assignments_view, name='assignments'),
    
    # Teacher URLs
    path('teacher/sections/', views.teacher_sections_view, name='teacher_sections'),
    path('teacher/section/<int:section_id>/', views.teacher_section_detail_view, name='teacher_section_detail'),
    path('teacher/section/<int:section_id>/students/', views.teacher_students_view, name='teacher_students'),
    path('teacher/section/<int:section_id>/assignments/', views.teacher_assignments_view, name='teacher_assignments'),
    path('teacher/section/<int:section_id>/announcements/', views.section_announcements_view, name='section_announcements'),
    path('teacher/section/<int:section_id>/resources/', views.section_resources_view, name='section_resources'),
    path('teacher/section/<int:section_id>/upload-material/', views.upload_material_view, name='upload_material'),
    path('teacher/section/<int:section_id>/create-assignment/', views.create_assignment_view, name='create_assignment'),
    path('teacher/section/<int:section_id>/assignment/<int:assignment_id>/edit/', views.edit_assignment_view, name='edit_assignment'),
    path('teacher/section/<int:section_id>/assignment/<int:assignment_id>/delete/', views.delete_assignment_view, name='delete_assignment'),
    path('teacher/section/<int:section_id>/assignment/<int:assignment_id>/submissions/', views.assignment_submissions_view, name='assignment_submissions'),
    path('teacher/section/<int:section_id>/assignment/<int:assignment_id>/submission/<int:submission_id>/grade/', views.grade_submission_view, name='grade_submission'),
    path('teacher/section/<int:section_id>/create-quiz/', views.create_quiz_view, name='create_quiz'),
    path('teacher/section/<int:section_id>/quiz/<int:quiz_id>/edit/', views.edit_quiz_view, name='edit_quiz'),
    path('teacher/section/<int:section_id>/quiz/<int:quiz_id>/delete/', views.delete_quiz_view, name='delete_quiz'),
    path('teacher/section/<int:section_id>/quiz/<int:quiz_id>/attempts/', views.quiz_attempts_view, name='quiz_attempts'),
    path('teacher/section/<int:section_id>/analytics/', views.teacher_analytics_view, name='teacher_analytics'),
    path('teacher/section/<int:section_id>/settings/', views.teacher_section_settings_view, name='teacher_section_settings'),
    
    # Admin URLs
    path('admin/manage/', views.manage_courses_view, name='manage_courses'),
    path('admin/create-course/', views.create_course_view, name='create_course'),
    path('admin/create-section/', views.create_section_view, name='create_section'),
]