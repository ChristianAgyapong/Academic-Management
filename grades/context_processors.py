from grades.models import AssignmentSubmission


def grades_processor(request):
    """Add pending grades count to all templates for teachers"""
    if request.user.is_authenticated and hasattr(request.user, 'profile'):
        if hasattr(request.user.profile, 'teacher'):
            teacher = request.user.profile.teacher
            # Count pending submissions (submitted but not graded)
            pending_count = AssignmentSubmission.objects.filter(
                assignment__section__teacher=teacher,
                is_graded=False
            ).exclude(submission_date__isnull=True).count()
            
            return {
                'pending_grades': pending_count,
            }
    
    return {
        'pending_grades': 0,
    }
