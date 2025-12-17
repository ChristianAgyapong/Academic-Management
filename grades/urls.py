from django.urls import path
from . import views

app_name = 'grades'

urlpatterns = [
    path('my-grades/', views.student_grades_view, name='student_grades'),
    path('transcript/', views.transcript_view, name='transcript'),
    
    # Teacher URLs
    path('teacher/sections/', views.teacher_grading_sections_view, name='teacher_grading_sections'),
    path('teacher/section/<int:section_id>/grades/', views.grade_students_view, name='grade_students'),
    path('teacher/section/<int:section_id>/assignments/', views.grade_assignments_view, name='grade_assignments'),
    path('teacher/assignment/<int:assignment_id>/submissions/', views.assignment_submissions_view, name='assignment_submissions'),
    
    # Grade management for teachers
    path('teacher/section/<int:section_id>/component/add/', views.add_grade_component, name='add_grade_component'),
    path('teacher/section/<int:section_id>/student/<int:student_id>/component/<int:component_id>/edit/', views.edit_grade, name='edit_grade'),
    path('teacher/grade/<int:grade_id>/delete/', views.delete_grade, name='delete_grade'),
    path('teacher/section/<int:section_id>/student/<int:student_id>/detail/', views.student_grade_detail, name='student_grade_detail'),
]