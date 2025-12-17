from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from accounts.models import Profile, Student, Teacher
from courses.models import Section, Assignment
from .models import Grade, GradeComponent, AssignmentSubmission, FinalGrade
from django.db import transaction
import json

# Create your views here.

@login_required
def student_grades_view(request):
    # Placeholder - implement student grades view
    return render(request, 'grades/student_grades.html', {})

@login_required
def transcript_view(request):
    # Placeholder - implement transcript view
    return render(request, 'grades/transcript.html', {})

@login_required
def teacher_grading_sections_view(request):
    # Placeholder - implement teacher grading sections view
    return render(request, 'grades/teacher_grading_sections.html', {})

@login_required
def grade_students_view(request, section_id):
    # Placeholder - implement grade students view
    messages.info(request, 'Grading feature coming soon!')
    return redirect('grades:teacher_grading_sections')

@login_required
def grade_assignments_view(request, section_id):
    # Placeholder - implement grade assignments view
    messages.info(request, 'Assignment grading feature coming soon!')
    return redirect('grades:teacher_grading_sections')

@login_required
def assignment_submissions_view(request, assignment_id):
    # Placeholder - implement assignment submissions view
    return render(request, 'grades/assignment_submissions.html', {})

@login_required
def add_grade_component(request, section_id):
    """Add a new grade component to a section (teacher only)"""
    section = get_object_or_404(Section, id=section_id)
    profile = get_object_or_404(Profile, user=request.user)
    
    # Verify teacher owns this section
    if profile.role != 'teacher':
        messages.error(request, 'Only teachers can add grade components.')
        return redirect('courses:gradebook', section_id=section_id)
    
    teacher = get_object_or_404(Teacher, profile=profile)
    if section.teacher != teacher:
        messages.error(request, 'You do not have permission to modify this section.')
        return redirect('courses:gradebook', section_id=section_id)
    
    if request.method == 'POST':
        name = request.POST.get('name')
        weight_percentage = request.POST.get('weight_percentage')
        max_points = request.POST.get('max_points', 100)
        
        try:
            component = GradeComponent.objects.create(
                section=section,
                name=name,
                weight_percentage=float(weight_percentage),
                max_points=int(max_points)
            )
            messages.success(request, f'Grade component "{name}" added successfully.')
        except Exception as e:
            messages.error(request, f'Error adding grade component: {str(e)}')
    
    return redirect('courses:gradebook', section_id=section_id)

@login_required
def edit_grade(request, section_id, student_id, component_id):
    """Edit or add a grade for a student (teacher only)"""
    section = get_object_or_404(Section, id=section_id)
    student = get_object_or_404(Student, id=student_id)
    component = get_object_or_404(GradeComponent, id=component_id)
    profile = get_object_or_404(Profile, user=request.user)
    
    # Verify teacher owns this section
    if profile.role != 'teacher':
        messages.error(request, 'Only teachers can edit grades.')
        return redirect('courses:gradebook', section_id=section_id)
    
    teacher = get_object_or_404(Teacher, profile=profile)
    if section.teacher != teacher:
        messages.error(request, 'You do not have permission to modify grades in this section.')
        return redirect('courses:gradebook', section_id=section_id)
    
    if request.method == 'POST':
        points_earned = request.POST.get('points_earned')
        comments = request.POST.get('comments', '')
        
        try:
            grade, created = Grade.objects.update_or_create(
                student=student,
                component=component,
                defaults={
                    'section': section,
                    'points_earned': float(points_earned),
                    'comments': comments
                }
            )
            action = 'added' if created else 'updated'
            messages.success(request, f'Grade {action} successfully for {student.profile.user.get_full_name()}.')
        except Exception as e:
            messages.error(request, f'Error saving grade: {str(e)}')
    
    return redirect('courses:gradebook', section_id=section_id)

@login_required
@require_POST
def delete_grade(request, grade_id):
    """Delete a grade (teacher only)"""
    grade = get_object_or_404(Grade, id=grade_id)
    profile = get_object_or_404(Profile, user=request.user)
    
    # Verify teacher owns this section
    if profile.role != 'teacher':
        return JsonResponse({'success': False, 'error': 'Only teachers can delete grades.'})
    
    teacher = get_object_or_404(Teacher, profile=profile)
    if grade.section.teacher != teacher:
        return JsonResponse({'success': False, 'error': 'You do not have permission to delete this grade.'})
    
    try:
        student_name = grade.student.profile.user.get_full_name()
        component_name = grade.component.name
        grade.delete()
        return JsonResponse({
            'success': True, 
            'message': f'Grade deleted for {student_name} - {component_name}'
        })
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)})

@login_required
def student_grade_detail(request, section_id, student_id):
    """View detailed grades for a specific student (teacher only)"""
    section = get_object_or_404(Section, id=section_id)
    student = get_object_or_404(Student, id=student_id)
    profile = get_object_or_404(Profile, user=request.user)
    
    # Verify teacher owns this section
    if profile.role != 'teacher':
        messages.error(request, 'Only teachers can view detailed student grades.')
        return redirect('courses:gradebook', section_id=section_id)
    
    teacher = get_object_or_404(Teacher, profile=profile)
    if section.teacher != teacher:
        messages.error(request, 'You do not have permission to view grades in this section.')
        return redirect('courses:gradebook', section_id=section_id)
    
    # Get all grade components for this section
    components = GradeComponent.objects.filter(section=section).order_by('name')
    
    # Get all grades for this student in this section
    grades = Grade.objects.filter(
        student=student,
        section=section
    ).select_related('component').order_by('component__name')
    
    # Create a mapping for easy access
    grade_map = {grade.component.id: grade for grade in grades}
    
    # Get assignment submissions
    assignment_submissions = AssignmentSubmission.objects.filter(
        student=student,
        assignment__section=section
    ).select_related('assignment').order_by('assignment__due_date')
    
    context = {
        'section': section,
        'student': student,
        'components': components,
        'grades': grades,
        'grade_map': grade_map,
        'assignment_submissions': assignment_submissions,
    }
    
    return render(request, 'grades/student_grade_detail.html', context)
