from django.db import models
from accounts.models import Student, Teacher

# Create your models here.

class AcademicYear(models.Model):
    name = models.CharField(max_length=50)  # e.g., "2023-2024"
    start_date = models.DateField()
    end_date = models.DateField()
    is_current = models.BooleanField(default=False)

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = "Academic Year"
        verbose_name_plural = "Academic Years"

class Semester(models.Model):
    name = models.CharField(max_length=50)  # e.g., "Fall 2023", "Spring 2024"
    academic_year = models.ForeignKey(AcademicYear, on_delete=models.CASCADE)
    start_date = models.DateField()
    end_date = models.DateField()
    is_current = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.name} - {self.academic_year}"

    class Meta:
        verbose_name = "Semester"
        verbose_name_plural = "Semesters"

class Course(models.Model):
    code = models.CharField(max_length=10, unique=True)
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    credits = models.PositiveIntegerField()
    department = models.CharField(max_length=100)
    prerequisites = models.ManyToManyField('self', blank=True, symmetrical=False)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.code} - {self.name}"

    class Meta:
        verbose_name = "Course"
        verbose_name_plural = "Courses"

class Section(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE)
    semester = models.ForeignKey(Semester, on_delete=models.CASCADE)
    teacher = models.ForeignKey(Teacher, on_delete=models.CASCADE)
    section_number = models.CharField(max_length=10)
    max_capacity = models.PositiveIntegerField(default=30)
    schedule = models.TextField()  # Day and time information
    classroom = models.CharField(max_length=50, blank=True)
    
    # Additional schedule fields
    schedule_days = models.CharField(max_length=100, blank=True, help_text="e.g., Monday, Wednesday, Friday")
    schedule_time = models.CharField(max_length=50, blank=True, help_text="e.g., 10:00 AM - 11:30 AM")
    lab_days = models.CharField(max_length=100, blank=True, help_text="e.g., Tuesday, Thursday")
    lab_time = models.CharField(max_length=50, blank=True, help_text="e.g., 2:00 PM - 4:00 PM")
    room = models.CharField(max_length=50, blank=True, help_text="e.g., Room 201")
    
    @property
    def name(self):
        return f"Section {self.section_number}"

    def __str__(self):
        return f"{self.course.code} - Section {self.section_number}"

    class Meta:
        verbose_name = "Section"
        verbose_name_plural = "Sections"
        unique_together = ['course', 'semester', 'section_number']

class Enrollment(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    section = models.ForeignKey(Section, on_delete=models.CASCADE)
    enrollment_date = models.DateTimeField(auto_now_add=True)
    status = models.CharField(
        max_length=20,
        choices=[
            ('enrolled', 'Enrolled'),
            ('dropped', 'Dropped'),
            ('completed', 'Completed')
        ],
        default='enrolled'
    )

    def __str__(self):
        return f"{self.student.profile.user.username} - {self.section}"

    class Meta:
        verbose_name = "Enrollment"
        verbose_name_plural = "Enrollments"
        unique_together = ['student', 'section']

class Material(models.Model):
    section = models.ForeignKey(Section, on_delete=models.CASCADE)
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    file = models.FileField(upload_to='materials/')
    upload_date = models.DateTimeField(auto_now_add=True)
    is_visible = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.title} - {self.section}"

    class Meta:
        verbose_name = "Course Material"
        verbose_name_plural = "Course Materials"


class MaterialView(models.Model):
    """Track which materials students have viewed/completed"""
    material = models.ForeignKey(Material, on_delete=models.CASCADE, related_name='views')
    student = models.ForeignKey('accounts.Student', on_delete=models.CASCADE, related_name='material_views')
    first_viewed = models.DateTimeField(auto_now_add=True)
    last_viewed = models.DateTimeField(auto_now=True)
    is_completed = models.BooleanField(default=False)
    completed_date = models.DateTimeField(null=True, blank=True)
    view_count = models.PositiveIntegerField(default=1)
    
    def __str__(self):
        status = "Completed" if self.is_completed else "In Progress"
        return f"{self.student.profile.user.get_full_name()} - {self.material.title} ({status})"
    
    def mark_completed(self):
        """Mark material as completed"""
        from django.utils import timezone
        if not self.is_completed:
            self.is_completed = True
            self.completed_date = timezone.now()
            self.save()
    
    class Meta:
        verbose_name = "Material View"
        verbose_name_plural = "Material Views"
        unique_together = ['material', 'student']
        ordering = ['-last_viewed']

class Assignment(models.Model):
    section = models.ForeignKey(Section, on_delete=models.CASCADE, related_name='assignments')
    title = models.CharField(max_length=200)
    description = models.TextField()
    due_date = models.DateTimeField()
    max_points = models.PositiveIntegerField(default=100)
    file = models.FileField(upload_to='assignments/', blank=True, null=True)
    created_date = models.DateTimeField(auto_now_add=True)
    is_visible = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.title} - {self.section}"
    
    @property
    def status(self):
        """Determine assignment status based on due date"""
        from django.utils import timezone
        now = timezone.now()
        if now < self.due_date:
            return 'pending'
        elif now.date() == self.due_date.date():
            return 'due_today'
        else:
            return 'overdue'

    class Meta:
        verbose_name = "Assignment"
        verbose_name_plural = "Assignments"
        ordering = ['due_date']

class AssignmentSubmission(models.Model):
    assignment = models.ForeignKey(Assignment, on_delete=models.CASCADE, related_name='submissions')
    student = models.ForeignKey('accounts.Student', on_delete=models.CASCADE, related_name='submissions')
    submitted_file = models.FileField(upload_to='submissions/')
    submitted_date = models.DateTimeField(auto_now_add=True)
    grade = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    feedback = models.TextField(blank=True)
    is_late = models.BooleanField(default=False)
    
    def __str__(self):
        return f"{self.student.profile.user.get_full_name()} - {self.assignment.title}"
    
    def save(self, *args, **kwargs):
        # Check if submission is late
        from django.utils import timezone
        if self.submitted_date and self.submitted_date > self.assignment.due_date:
            self.is_late = True
        super().save(*args, **kwargs)
    
    class Meta:
        verbose_name = "Assignment Submission"
        verbose_name_plural = "Assignment Submissions"
        ordering = ['-submitted_date']

class LearningObjective(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='learning_objectives')
    description = models.TextField()
    order = models.PositiveIntegerField(default=0)
    
    def __str__(self):
        return f"{self.course.code} - Objective {self.order}"
    
    class Meta:
        verbose_name = "Learning Objective"
        verbose_name_plural = "Learning Objectives"
        ordering = ['order']

class AssessmentMethod(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='assessment_methods')
    name = models.CharField(max_length=100)  # e.g., "Assignments", "Midterm Exam"
    percentage = models.PositiveIntegerField()  # e.g., 30 for 30%
    description = models.TextField()
    order = models.PositiveIntegerField(default=0)
    
    def __str__(self):
        return f"{self.course.code} - {self.name} ({self.percentage}%)"
    
    class Meta:
        verbose_name = "Assessment Method"
        verbose_name_plural = "Assessment Methods"
        ordering = ['order']

class CoursePolicy(models.Model):
    POLICY_TYPES = [
        ('attendance', 'Attendance Policy'),
        ('late_submission', 'Late Submission Policy'),
        ('academic_integrity', 'Academic Integrity'),
        ('grading', 'Grading Policy'),
        ('other', 'Other'),
    ]
    
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='policies')
    policy_type = models.CharField(max_length=50, choices=POLICY_TYPES)
    title = models.CharField(max_length=200)
    description = models.TextField()
    order = models.PositiveIntegerField(default=0)
    
    def __str__(self):
        return f"{self.course.code} - {self.title}"
    
    class Meta:
        verbose_name = "Course Policy"
        verbose_name_plural = "Course Policies"
        ordering = ['order']

class Lesson(models.Model):
    LESSON_TYPES = [
        ('video', 'Video Lecture'),
        ('reading', 'Reading Material'),
        ('document', 'Document'),
        ('presentation', 'Presentation'),
        ('other', 'Other'),
    ]
    
    section = models.ForeignKey(Section, on_delete=models.CASCADE, related_name='lessons')
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    lesson_type = models.CharField(max_length=20, choices=LESSON_TYPES, default='other')
    file = models.FileField(upload_to='lessons/', blank=True, null=True)
    video_url = models.URLField(blank=True, help_text="YouTube or external video URL")
    order = models.PositiveIntegerField(default=0)
    upload_date = models.DateTimeField(auto_now_add=True)
    is_visible = models.BooleanField(default=True)
    
    def __str__(self):
        return f"{self.title} - {self.section}"
    
    @property
    def file_extension(self):
        if self.file:
            return self.file.name.split('.')[-1].lower()
        return None
    
    class Meta:
        verbose_name = "Lesson"
        verbose_name_plural = "Lessons"
        ordering = ['order', 'upload_date']


class LessonView(models.Model):
    """Track which lessons students have viewed/completed"""
    lesson = models.ForeignKey(Lesson, on_delete=models.CASCADE, related_name='views')
    student = models.ForeignKey('accounts.Student', on_delete=models.CASCADE, related_name='lesson_views')
    first_viewed = models.DateTimeField(auto_now_add=True)
    last_viewed = models.DateTimeField(auto_now=True)
    is_completed = models.BooleanField(default=False)
    completed_date = models.DateTimeField(null=True, blank=True)
    view_count = models.PositiveIntegerField(default=1)
    
    def __str__(self):
        status = "Completed" if self.is_completed else "In Progress"
        return f"{self.student.profile.user.get_full_name()} - {self.lesson.title} ({status})"
    
    def mark_completed(self):
        """Mark lesson as completed"""
        from django.utils import timezone
        if not self.is_completed:
            self.is_completed = True
            self.completed_date = timezone.now()
            self.save()
    
    class Meta:
        verbose_name = "Lesson View"
        verbose_name_plural = "Lesson Views"
        unique_together = ['lesson', 'student']
        ordering = ['-last_viewed']

class CalendarEvent(models.Model):
    EVENT_TYPES = [
        ('exam', 'Examination'),
        ('assignment', 'Assignment'),
        ('quiz', 'Quiz'),
        ('study_session', 'Study Session'),
        ('lecture', 'Lecture'),
        ('lab', 'Lab Session'),
        ('review', 'Review Session'),
        ('holiday', 'Holiday'),
        ('other', 'Other'),
    ]
    
    section = models.ForeignKey(Section, on_delete=models.CASCADE, related_name='calendar_events')
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    event_type = models.CharField(max_length=20, choices=EVENT_TYPES, default='other')
    event_date = models.DateField()
    start_time = models.TimeField(blank=True, null=True)
    end_time = models.TimeField(blank=True, null=True)
    location = models.CharField(max_length=100, blank=True)
    is_visible = models.BooleanField(default=True)
    created_date = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.title} - {self.event_date}"
    
    class Meta:
        verbose_name = "Calendar Event"
        verbose_name_plural = "Calendar Events"
        ordering = ['event_date', 'start_time']


class Announcement(models.Model):
    """Course announcements"""
    section = models.ForeignKey(Section, on_delete=models.CASCADE, related_name='announcements')
    subject = models.CharField(max_length=200)
    message = models.TextField()
    posted_by = models.ForeignKey(Teacher, on_delete=models.CASCADE)
    posted_date = models.DateTimeField(auto_now_add=True)
    is_visible = models.BooleanField(default=True)
    
    def __str__(self):
        return f"{self.subject} - {self.section.course.code}"
    
    class Meta:
        verbose_name = "Announcement"
        verbose_name_plural = "Announcements"
        ordering = ['-posted_date']


class DiscussionTopic(models.Model):
    """Discussion forum topics"""
    TOPIC_TYPES = [
        ('question', 'Question'),
        ('study_group', 'Study Group'),
        ('resource', 'Resource'),
        ('general', 'General Discussion'),
    ]
    
    section = models.ForeignKey(Section, on_delete=models.CASCADE, related_name='discussion_topics')
    title = models.CharField(max_length=200)
    description = models.TextField()
    topic_type = models.CharField(max_length=20, choices=TOPIC_TYPES, default='general')
    posted_by = models.ForeignKey('accounts.Profile', on_delete=models.CASCADE)
    posted_date = models.DateTimeField(auto_now_add=True)
    is_pinned = models.BooleanField(default=False)
    is_visible = models.BooleanField(default=True)
    views_count = models.PositiveIntegerField(default=0)
    
    def __str__(self):
        return f"{self.title} - {self.section.course.code}"
    
    @property
    def replies_count(self):
        return self.replies.count()
    
    class Meta:
        verbose_name = "Discussion Topic"
        verbose_name_plural = "Discussion Topics"
        ordering = ['-is_pinned', '-posted_date']


class DiscussionReply(models.Model):
    """Replies to discussion topics"""
    topic = models.ForeignKey(DiscussionTopic, on_delete=models.CASCADE, related_name='replies')
    message = models.TextField()
    posted_by = models.ForeignKey('accounts.Profile', on_delete=models.CASCADE)
    posted_date = models.DateTimeField(auto_now_add=True)
    is_visible = models.BooleanField(default=True)
    
    def __str__(self):
        return f"Reply to {self.topic.title} by {self.posted_by.user.username}"
    
    class Meta:
        verbose_name = "Discussion Reply"
        verbose_name_plural = "Discussion Replies"
        ordering = ['posted_date']


class Quiz(models.Model):
    """Quiz/Assessment model"""
    section = models.ForeignKey(Section, on_delete=models.CASCADE, related_name='quizzes')
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    time_limit = models.PositiveIntegerField(help_text="Time limit in minutes (leave blank for no time limit)", null=True, blank=True)
    start_date = models.DateTimeField(help_text="Quiz will be available starting from this date and time", null=True, blank=True)
    end_date = models.DateTimeField(help_text="Quiz will close after this date and time", null=True, blank=True)
    max_attempts = models.PositiveIntegerField(default=1, help_text="Maximum number of attempts allowed (0 for unlimited)")
    passing_score = models.DecimalField(max_digits=5, decimal_places=2, default=50.00, help_text="Passing score percentage (e.g., 70.00 for 70%)")
    show_correct_answers = models.BooleanField(default=True, help_text="Show correct answers to students after submission")
    randomize_questions = models.BooleanField(default=False, help_text="Randomize question order for each student")
    allow_backtrack = models.BooleanField(default=True, help_text="Allow students to go back to previous questions")
    is_visible = models.BooleanField(default=True, help_text="Make quiz visible to students")
    created_date = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.title} - {self.section}"
    
    @property
    def total_points(self):
        return sum(q.points for q in self.questions.all())
    
    @property
    def is_active(self):
        from django.utils import timezone
        now = timezone.now()
        if self.start_date and self.end_date:
            return self.start_date <= now <= self.end_date
        elif self.start_date:
            return self.start_date <= now
        elif self.end_date:
            return now <= self.end_date
        return True  # No date restrictions
    
    class Meta:
        verbose_name = "Quiz"
        verbose_name_plural = "Quizzes"
        ordering = ['-created_date']


class QuizQuestion(models.Model):
    """Quiz question model - supports multiple choice, true/false, and fill in the blank"""
    QUESTION_TYPES = [
        ('multiple_choice', 'Multiple Choice'),
        ('true_false', 'True/False'),
        ('fill_in_blank', 'Fill in the Blank'),
    ]
    
    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE, related_name='questions')
    question_text = models.TextField()
    question_type = models.CharField(max_length=20, choices=QUESTION_TYPES, default='multiple_choice')
    points = models.DecimalField(max_digits=5, decimal_places=2, default=1.00)
    order = models.PositiveIntegerField(default=0)
    correct_answer = models.TextField(blank=True, help_text="For fill-in-the-blank questions, enter the correct answer(s). Separate multiple accepted answers with semicolons (e.g., 'answer1;answer2')")
    case_sensitive = models.BooleanField(default=False, help_text="For fill-in-the-blank: should answer matching be case sensitive?")
    
    def __str__(self):
        return f"Q{self.order}: {self.question_text[:50]}"
    
    def check_fill_in_answer(self, student_answer):
        """Check if student's answer matches any of the correct answers for fill-in-the-blank questions"""
        if not self.correct_answer or not student_answer:
            return False
        
        correct_answers = [ans.strip() for ans in self.correct_answer.split(';')]
        student_ans = student_answer.strip()
        
        if self.case_sensitive:
            return student_ans in correct_answers
        else:
            return student_ans.lower() in [ans.lower() for ans in correct_answers]
    
    class Meta:
        verbose_name = "Quiz Question"
        verbose_name_plural = "Quiz Questions"
        ordering = ['order']


class QuizChoice(models.Model):
    """Answer choices for quiz questions"""
    question = models.ForeignKey(QuizQuestion, on_delete=models.CASCADE, related_name='choices')
    choice_text = models.CharField(max_length=500)
    is_correct = models.BooleanField(default=False)
    order = models.PositiveIntegerField(default=0)
    
    def __str__(self):
        correct = "✓" if self.is_correct else "✗"
        return f"{correct} {self.choice_text[:30]}"
    
    class Meta:
        verbose_name = "Quiz Choice"
        verbose_name_plural = "Quiz Choices"
        ordering = ['order']


class QuizAttempt(models.Model):
    """Student quiz attempt/submission"""
    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE, related_name='attempts')
    student = models.ForeignKey('accounts.Student', on_delete=models.CASCADE, related_name='quiz_attempts')
    attempt_number = models.PositiveIntegerField(default=1)
    started_at = models.DateTimeField(auto_now_add=True)
    submitted_at = models.DateTimeField(null=True, blank=True)
    score = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    percentage = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    time_taken = models.DurationField(null=True, blank=True)
    is_completed = models.BooleanField(default=False)
    
    def __str__(self):
        return f"{self.student.profile.user.get_full_name()} - {self.quiz.title} (Attempt {self.attempt_number})"
    
    def calculate_score(self):
        """Calculate the score based on answers"""
        correct_answers = self.answers.filter(is_correct=True).count()
        total_questions = self.quiz.questions.count()
        
        if total_questions > 0:
            self.score = sum(answer.question.points for answer in self.answers.filter(is_correct=True))
            total_points = self.quiz.total_points
            self.percentage = (self.score / total_points * 100) if total_points > 0 else 0
        else:
            self.score = 0
            self.percentage = 0
        
        self.save()
        return self.score
    
    @property
    def passed(self):
        if self.percentage is not None:
            return self.percentage >= self.quiz.passing_score
        return False
    
    class Meta:
        verbose_name = "Quiz Attempt"
        verbose_name_plural = "Quiz Attempts"
        ordering = ['-started_at']
        unique_together = ['quiz', 'student', 'attempt_number']


class QuizAnswer(models.Model):
    """Student's answer to a quiz question"""
    attempt = models.ForeignKey(QuizAttempt, on_delete=models.CASCADE, related_name='answers')
    question = models.ForeignKey(QuizQuestion, on_delete=models.CASCADE)
    selected_choice = models.ForeignKey(QuizChoice, on_delete=models.CASCADE, null=True, blank=True, help_text="For multiple choice and true/false questions")
    text_answer = models.TextField(blank=True, help_text="For fill-in-the-blank questions")
    is_correct = models.BooleanField(default=False)
    
    def __str__(self):
        return f"{self.attempt.student.profile.user.username} - Q{self.question.order}"
    
    def save(self, *args, **kwargs):
        # Auto-check if answer is correct based on question type
        if self.question.question_type == 'fill_in_blank':
            # For fill-in-the-blank, use the check_fill_in_answer method
            self.is_correct = self.question.check_fill_in_answer(self.text_answer)
        elif self.selected_choice:
            # For multiple choice and true/false
            self.is_correct = self.selected_choice.is_correct
        else:
            self.is_correct = False
        
        super().save(*args, **kwargs)
    
    class Meta:
        verbose_name = "Quiz Answer"
        verbose_name_plural = "Quiz Answers"
        unique_together = ['attempt', 'question']


class GradeBook(models.Model):
    """Aggregate view of all student grades in a section"""
    section = models.ForeignKey(Section, on_delete=models.CASCADE, related_name='gradebook_entries')
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='gradebook_entries')
    
    # Grade components
    assignment_total = models.DecimalField(max_digits=5, decimal_places=2, default=0, help_text="Total points from assignments")
    assignment_earned = models.DecimalField(max_digits=5, decimal_places=2, default=0, help_text="Points earned from assignments")
    
    quiz_total = models.DecimalField(max_digits=5, decimal_places=2, default=0, help_text="Total points from quizzes")
    quiz_earned = models.DecimalField(max_digits=5, decimal_places=2, default=0, help_text="Points earned from quizzes")
    
    exam_total = models.DecimalField(max_digits=5, decimal_places=2, default=0, help_text="Total points from exams")
    exam_earned = models.DecimalField(max_digits=5, decimal_places=2, default=0, help_text="Points earned from exams")
    
    # Calculated fields
    total_points_possible = models.DecimalField(max_digits=6, decimal_places=2, default=0)
    total_points_earned = models.DecimalField(max_digits=6, decimal_places=2, default=0)
    percentage = models.DecimalField(max_digits=5, decimal_places=2, default=0, help_text="Overall percentage")
    letter_grade = models.CharField(max_length=2, blank=True, help_text="A, B+, B, C+, etc.")
    
    # Metadata
    last_updated = models.DateTimeField(auto_now=True)
    
    def calculate_totals(self):
        """Recalculate all grade components"""
        from grades.models import Grade, GradeComponent
        
        # Initialize totals
        total_weighted_score = 0
        total_weight = 0
        
        # Get all grade components for this section
        components = GradeComponent.objects.filter(section=self.section)
        
        if components.exists():
            # If grade components are defined, use weighted calculation
            for component in components:
                # Get student's grade for this component
                try:
                    grade = Grade.objects.get(
                        student=self.student,
                        section=self.section,
                        component=component
                    )
                    # Calculate percentage for this component
                    if component.max_points > 0:
                        component_percentage = (grade.points_earned / component.max_points) * 100
                        # Apply weight
                        weighted_score = component_percentage * (component.weight_percentage / 100)
                        total_weighted_score += weighted_score
                        total_weight += component.weight_percentage
                except Grade.DoesNotExist:
                    # Component not graded yet, skip
                    pass
            
            # Calculate final percentage based on weights
            if total_weight > 0:
                self.percentage = total_weighted_score
            else:
                self.percentage = 0
            
            # Store component breakdowns for display
            self.assignment_total = 0
            self.assignment_earned = 0
            self.quiz_total = 0
            self.quiz_earned = 0
            self.exam_total = 0
            self.exam_earned = 0
            
            for component in components:
                try:
                    grade = Grade.objects.get(
                        student=self.student,
                        section=self.section,
                        component=component
                    )
                    # Categorize by component name (you can make this more sophisticated)
                    component_name_lower = component.name.lower()
                    if 'assignment' in component_name_lower or 'homework' in component_name_lower:
                        self.assignment_total += component.max_points
                        self.assignment_earned += grade.points_earned
                    elif 'quiz' in component_name_lower:
                        self.quiz_total += component.max_points
                        self.quiz_earned += grade.points_earned
                    elif 'exam' in component_name_lower or 'test' in component_name_lower:
                        self.exam_total += component.max_points
                        self.exam_earned += grade.points_earned
                    else:
                        # Default to assignment
                        self.assignment_total += component.max_points
                        self.assignment_earned += grade.points_earned
                except Grade.DoesNotExist:
                    pass
            
            self.total_points_possible = sum(c.max_points for c in components)
            self.total_points_earned = sum(
                Grade.objects.filter(
                    student=self.student,
                    section=self.section,
                    component__in=components
                ).values_list('points_earned', flat=True)
            )
        else:
            # Fallback to old calculation method if no components defined
            # Get all assignment submissions
            submissions = AssignmentSubmission.objects.filter(
                student=self.student,
                assignment__section=self.section
            ).select_related('assignment')
            
            # Calculate assignment grades
            self.assignment_total = sum(s.assignment.max_points for s in submissions)
            self.assignment_earned = sum(s.grade or 0 for s in submissions if s.grade is not None)
            
            # Get all quiz attempts (best attempt per quiz)
            from django.db.models import Max
            quiz_attempts = QuizAttempt.objects.filter(
                student=self.student,
                quiz__section=self.section,
                is_completed=True
            ).select_related('quiz')
            
            # Group by quiz and get best attempt
            quiz_scores = {}
            for attempt in quiz_attempts:
                quiz_id = attempt.quiz.id
                if quiz_id not in quiz_scores or attempt.score > quiz_scores[quiz_id]['earned']:
                    quiz_scores[quiz_id] = {
                        'total': attempt.quiz.total_points,
                        'earned': attempt.score
                    }
            
            self.quiz_total = sum(q['total'] for q in quiz_scores.values())
            self.quiz_earned = sum(q['earned'] for q in quiz_scores.values())
            
            # For exams, we'll look for quizzes marked as exams or with "exam" in title
            exam_quizzes = QuizAttempt.objects.filter(
                student=self.student,
                quiz__section=self.section,
                quiz__title__icontains='exam',
                is_completed=True
            ).select_related('quiz')
            
            exam_scores = {}
            for attempt in exam_quizzes:
                quiz_id = attempt.quiz.id
                if quiz_id not in exam_scores or attempt.score > exam_scores[quiz_id]['earned']:
                    exam_scores[quiz_id] = {
                        'total': attempt.quiz.total_points,
                        'earned': attempt.score
                    }
            
            self.exam_total = sum(e['total'] for e in exam_scores.values())
            self.exam_earned = sum(e['earned'] for e in exam_scores.values())
            
            # Calculate overall totals
            self.total_points_possible = self.assignment_total + self.quiz_total + self.exam_total
            self.total_points_earned = self.assignment_earned + self.quiz_earned + self.exam_earned
            
            # Calculate percentage
            if self.total_points_possible > 0:
                self.percentage = (self.total_points_earned / self.total_points_possible) * 100
            else:
                self.percentage = 0
        
        # Calculate letter grade
        self.letter_grade = self.calculate_letter_grade()
        
        self.save()
    
    def calculate_letter_grade(self):
        """Convert percentage to letter grade"""
        p = float(self.percentage)
        if p >= 93:
            return 'A'
        elif p >= 90:
            return 'A-'
        elif p >= 87:
            return 'B+'
        elif p >= 83:
            return 'B'
        elif p >= 80:
            return 'B-'
        elif p >= 77:
            return 'C+'
        elif p >= 73:
            return 'C'
        elif p >= 70:
            return 'C-'
        elif p >= 67:
            return 'D+'
        elif p >= 63:
            return 'D'
        elif p >= 60:
            return 'D-'
        else:
            return 'F'
    
    @property
    def assignment_percentage(self):
        if self.assignment_total > 0:
            return (self.assignment_earned / self.assignment_total) * 100
        return 0
    
    @property
    def quiz_percentage(self):
        if self.quiz_total > 0:
            return (self.quiz_earned / self.quiz_total) * 100
        return 0
    
    @property
    def exam_percentage(self):
        if self.exam_total > 0:
            return (self.exam_earned / self.exam_total) * 100
        return 0
    
    def __str__(self):
        return f"{self.student.profile.user.username} - {self.section} - {self.letter_grade}"
    
    class Meta:
        verbose_name = "Grade Book Entry"
        verbose_name_plural = "Grade Book"
        unique_together = ['section', 'student']
        ordering = ['section', '-percentage']
