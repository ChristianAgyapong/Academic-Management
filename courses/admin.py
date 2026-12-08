from django.contrib import admin
from .models import (
    AcademicYear, Semester, Course, Section, Enrollment, Material, MaterialView, Assignment, AssignmentSubmission,
    LearningObjective, AssessmentMethod, CoursePolicy, Lesson, LessonView, CalendarEvent, Announcement,
    DiscussionTopic, DiscussionReply, Quiz, QuizQuestion, QuizChoice, QuizAttempt, QuizAnswer, GradeBooks
)

# Register your models here.

@admin.register(AcademicYear)
class AcademicYearAdmin(admin.ModelAdmin):
    list_display = ['name', 'start_date', 'end_date', 'is_current']
    list_filter = ['is_current']
    
@admin.register(Semester)
class SemesterAdmin(admin.ModelAdmin):
    list_display = ['name', 'academic_year', 'start_date', 'end_date', 'is_current']
    list_filter = ['is_current', 'academic_year']

@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ['code', 'name', 'department', 'credits', 'is_active']
    list_filter = ['department', 'is_active', 'credits']
    search_fields = ['code', 'name', 'department']

@admin.register(Section)
class SectionAdmin(admin.ModelAdmin):
    list_display = ['course', 'section_number', 'teacher', 'semester', 'max_capacity', 'room']
    list_filter = ['semester', 'course__department']
    search_fields = ['course__code', 'course__name', 'teacher__profile__user__last_name']
    fieldsets = (
        ('Basic Information', {
            'fields': ('course', 'semester', 'teacher', 'section_number', 'max_capacity')
        }),
        ('Schedule Information', {
            'fields': ('schedule_days', 'schedule_time', 'lab_days', 'lab_time', 'room', 'schedule', 'classroom')
        }),
    )

@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):
    list_display = ['student', 'section', 'enrollment_date', 'status']
    list_filter = ['status', 'enrollment_date', 'section__semester']
    search_fields = ['student__profile__user__username', 'section__course__code']

@admin.register(Material)
class MaterialAdmin(admin.ModelAdmin):
    list_display = ['title', 'section', 'upload_date', 'is_visible']
    list_filter = ['upload_date', 'is_visible', 'section__course']
    search_fields = ['title', 'section__course__code']


@admin.register(MaterialView)
class MaterialViewAdmin(admin.ModelAdmin):
    list_display = ['student', 'material', 'first_viewed', 'last_viewed', 'is_completed', 'view_count']
    list_filter = ['is_completed', 'first_viewed', 'material__section']
    search_fields = ['student__profile__user__username', 'material__title']
    readonly_fields = ['first_viewed', 'last_viewed', 'view_count']
    actions = ['mark_as_completed']
    
    def mark_as_completed(self, request, queryset):
        for view in queryset:
            view.mark_completed()
        self.message_user(request, f"{queryset.count()} material views marked as completed.")
    mark_as_completed.short_description = "Mark selected as completed"

@admin.register(Assignment)
class AssignmentAdmin(admin.ModelAdmin):
    list_display = ['title', 'section', 'due_date', 'max_points', 'is_visible', 'created_date']
    list_filter = ['due_date', 'created_date', 'is_visible', 'section__course']
    search_fields = ['title', 'section__course__code', 'description']
    date_hierarchy = 'due_date'
    fieldsets = (
        ('Basic Information', {
            'fields': ('section', 'title', 'description', 'max_points')
        }),
        ('Files & Dates', {
            'fields': ('file', 'due_date')
        }),
        ('Visibility', {
            'fields': ('is_visible',)
        }),
    )

@admin.register(AssignmentSubmission)
class AssignmentSubmissionAdmin(admin.ModelAdmin):
    list_display = ['student', 'assignment', 'submitted_date', 'grade', 'is_late']
    list_filter = ['submitted_date', 'is_late', 'assignment__section']
    search_fields = ['student__profile__user__username', 'assignment__title']
    date_hierarchy = 'submitted_date'
    fieldsets = (
        ('Submission Info', {
            'fields': ('assignment', 'student', 'submitted_file', 'is_late')
        }),
        ('Grading', {
            'fields': ('grade', 'feedback')
        }),
    )
    readonly_fields = ['is_late']

@admin.register(LearningObjective)
class LearningObjectiveAdmin(admin.ModelAdmin):
    list_display = ['course', 'description', 'order']
    list_filter = ['course']
    search_fields = ['course__code', 'course__name', 'description']
    ordering = ['course', 'order']

@admin.register(AssessmentMethod)
class AssessmentMethodAdmin(admin.ModelAdmin):
    list_display = ['course', 'name', 'percentage', 'order']
    list_filter = ['course']
    search_fields = ['course__code', 'name']
    ordering = ['course', 'order']

@admin.register(CoursePolicy)
class CoursePolicyAdmin(admin.ModelAdmin):
    list_display = ['course', 'policy_type', 'title', 'order']
    list_filter = ['course', 'policy_type']
    search_fields = ['course__code', 'title', 'description']
    ordering = ['course', 'order']

@admin.register(Lesson)
class LessonAdmin(admin.ModelAdmin):
    list_display = ['title', 'section', 'lesson_type', 'upload_date', 'is_visible', 'order']
    list_filter = ['lesson_type', 'is_visible', 'upload_date', 'section__course']
    search_fields = ['title', 'description', 'section__course__code']
    ordering = ['section', 'order', 'upload_date']
    fieldsets = (
        ('Basic Information', {
            'fields': ('section', 'title', 'description', 'lesson_type', 'order')
        }),
        ('Content', {
            'fields': ('file', 'video_url')
        }),
        ('Visibility', {
            'fields': ('is_visible',)
        }),
    )


@admin.register(LessonView)
class LessonViewAdmin(admin.ModelAdmin):
    list_display = ['student', 'lesson', 'first_viewed', 'last_viewed', 'is_completed', 'view_count']
    list_filter = ['is_completed', 'first_viewed', 'lesson__section']
    search_fields = ['student__profile__user__username', 'lesson__title']
    readonly_fields = ['first_viewed', 'last_viewed', 'view_count']
    actions = ['mark_as_completed']
    
    def mark_as_completed(self, request, queryset):
        for view in queryset:
            view.mark_completed()
        self.message_user(request, f"{queryset.count()} lesson views marked as completed.")
    mark_as_completed.short_description = "Mark selected as completed"

@admin.register(CalendarEvent)
class CalendarEventAdmin(admin.ModelAdmin):
    list_display = ['title', 'section', 'event_type', 'event_date', 'start_time', 'location', 'is_visible']
    list_filter = ['event_type', 'is_visible', 'event_date', 'section__course']
    search_fields = ['title', 'description', 'section__course__code', 'location']
    ordering = ['event_date', 'start_time']
    date_hierarchy = 'event_date'
    fieldsets = (
        ('Basic Information', {
            'fields': ('section', 'title', 'description', 'event_type')
        }),
        ('Date & Time', {
            'fields': ('event_date', 'start_time', 'end_time', 'location')
        }),
        ('Visibility', {
            'fields': ('is_visible',)
        }),
    )


@admin.register(Announcement)
class AnnouncementAdmin(admin.ModelAdmin):
    list_display = ['subject', 'section', 'posted_by', 'posted_date', 'is_visible']
    list_filter = ['is_visible', 'posted_date', 'section__course']
    search_fields = ['subject', 'message', 'section__course__code']
    ordering = ['-posted_date']
    date_hierarchy = 'posted_date'
    fieldsets = (
        ('Basic Information', {
            'fields': ('section', 'posted_by', 'subject', 'message')
        }),
        ('Visibility', {
            'fields': ('is_visible',)
        }),
    )


@admin.register(DiscussionTopic)
class DiscussionTopicAdmin(admin.ModelAdmin):
    list_display = ['title', 'section', 'topic_type', 'posted_by', 'posted_date', 'is_pinned', 'views_count', 'is_visible']
    list_filter = ['is_pinned', 'is_visible', 'topic_type', 'posted_date', 'section__course']
    search_fields = ['title', 'description', 'section__course__code', 'posted_by__user__username']
    ordering = ['-is_pinned', '-posted_date']
    date_hierarchy = 'posted_date'
    fieldsets = (
        ('Basic Information', {
            'fields': ('section', 'posted_by', 'title', 'description', 'topic_type')
        }),
        ('Settings', {
            'fields': ('is_pinned', 'is_visible', 'views_count')
        }),
    )


@admin.register(DiscussionReply)
class DiscussionReplyAdmin(admin.ModelAdmin):
    list_display = ['topic', 'posted_by', 'posted_date', 'is_visible']
    list_filter = ['is_visible', 'posted_date', 'topic__section__course']
    search_fields = ['message', 'topic__title', 'posted_by__user__username']
    ordering = ['-posted_date']
    date_hierarchy = 'posted_date'
    fieldsets = (
        ('Basic Information', {
            'fields': ('topic', 'posted_by', 'message')
        }),
        ('Visibility', {
            'fields': ('is_visible',)
        }),
    )


# Quiz inline admins
class QuizChoiceInline(admin.TabularInline):
    model = QuizChoice
    extra = 4
    fields = ['choice_text', 'is_correct', 'order']
    verbose_name = "Answer Choice"
    verbose_name_plural = "Answer Choices (Check 'is_correct' for the right answer)"


class QuizQuestionInline(admin.TabularInline):
    model = QuizQuestion
    extra = 1
    fields = ['question_text', 'question_type', 'points', 'order']
    show_change_link = True
    verbose_name = "Question"
    verbose_name_plural = "Questions (Click to add answer choices)"


@admin.register(Quiz)
class QuizAdmin(admin.ModelAdmin):
    list_display = ['title', 'section', 'start_date', 'end_date', 'time_limit', 'is_active', 'is_visible']
    list_filter = ['is_visible', 'start_date', 'end_date', 'section__course']
    search_fields = ['title', 'description', 'section__course__code']
    ordering = ['-created_date']
    date_hierarchy = 'start_date'
    inlines = [QuizQuestionInline]
    readonly_fields = ['total_points', 'is_active']
    fieldsets = (
        ('Basic Information', {
            'fields': ('section', 'title', 'description'),
            'description': 'Enter the quiz details and select which section this quiz belongs to.'
        }),
        ('Availability Schedule', {
            'fields': ('start_date', 'end_date', 'is_visible'),
            'description': 'Set the time range when students can take this quiz. Leave blank for no date restrictions.'
        }),
        ('Quiz Settings', {
            'fields': ('time_limit', 'max_attempts', 'passing_score', 'show_correct_answers', 'randomize_questions', 'allow_backtrack'),
            'description': 'Configure quiz behavior and grading settings.'
        }),
        ('Information', {
            'fields': ('total_points', 'is_active'),
            'classes': ('collapse',),
            'description': 'Auto-calculated fields based on quiz questions.'
        }),
    )
    
    def get_readonly_fields(self, request, obj=None):
        if obj:  # Editing an existing object
            return self.readonly_fields + ['total_points', 'is_active']
        return self.readonly_fields


@admin.register(QuizQuestion)
class QuizQuestionAdmin(admin.ModelAdmin):
    list_display = ['quiz', 'question_text_preview', 'question_type', 'points', 'order', 'correct_answer_preview']
    list_filter = ['question_type', 'quiz__section__course']
    search_fields = ['question_text', 'quiz__title']
    ordering = ['quiz', 'order']
    inlines = [QuizChoiceInline]
    fieldsets = (
        ('Question Details', {
            'fields': ('quiz', 'question_text', 'question_type', 'points', 'order')
        }),
        ('Fill-in-the-Blank Settings', {
            'fields': ('correct_answer', 'case_sensitive'),
            'description': '''
                <strong>For Fill-in-the-Blank questions ONLY:</strong><br>
                • Enter the correct answer(s) in the "Correct answer" field<br>
                • For multiple accepted answers, separate with semicolons (e.g., "Python;python")<br>
                • Check "Case sensitive" if you want exact case matching<br><br>
                <strong>For Multiple Choice & True/False:</strong><br>
                • Ignore these fields and use the "Answer Choices" section below<br>
                • Check the "is_correct" box for the right answer(s)
            ''',
            'classes': ('collapse',)
        }),
    )
    
    def question_text_preview(self, obj):
        return obj.question_text[:50] + "..." if len(obj.question_text) > 50 else obj.question_text
    question_text_preview.short_description = "Question"
    
    def correct_answer_preview(self, obj):
        """Show where the correct answer is stored"""
        if obj.question_type == 'fill_in_blank':
            if obj.correct_answer:
                return f"✓ {obj.correct_answer[:30]}..."
            return "⚠️ Not set"
        else:
            correct_choices = obj.choices.filter(is_correct=True).count()
            if correct_choices > 0:
                return f"✓ {correct_choices} correct choice(s)"
            return "⚠️ No correct choice marked"
    correct_answer_preview.short_description = "Correct Answer Status"
    
    def get_inlines(self, request, obj=None):
        """Only show choices inline for multiple choice and true/false questions"""
        if obj and obj.question_type == 'fill_in_blank':
            return []
        return [QuizChoiceInline]


@admin.register(QuizChoice)
class QuizChoiceAdmin(admin.ModelAdmin):
    list_display = ['question', 'choice_text_preview', 'is_correct', 'order']
    list_filter = ['is_correct', 'question__quiz__section__course']
    search_fields = ['choice_text', 'question__question_text']
    ordering = ['question', 'order']
    
    def choice_text_preview(self, obj):
        return obj.choice_text[:40] + "..." if len(obj.choice_text) > 40 else obj.choice_text
    choice_text_preview.short_description = "Choice"


@admin.register(QuizAttempt)
class QuizAttemptAdmin(admin.ModelAdmin):
    list_display = ['student', 'quiz', 'attempt_number', 'score', 'percentage', 'passed', 'started_at', 'submitted_at', 'is_completed']
    list_filter = ['is_completed', 'started_at', 'quiz__section__course']
    search_fields = ['student__profile__user__username', 'quiz__title']
    ordering = ['-started_at']
    date_hierarchy = 'started_at'
    readonly_fields = ['started_at', 'score', 'percentage', 'time_taken']


@admin.register(QuizAnswer)
class QuizAnswerAdmin(admin.ModelAdmin):
    list_display = ['attempt', 'question', 'get_answer', 'is_correct']
    list_filter = ['is_correct', 'question__question_type', 'attempt__quiz__section__course']
    search_fields = ['attempt__student__profile__user__username', 'question__question_text', 'text_answer']
    readonly_fields = ['is_correct']
    
    def get_answer(self, obj):
        """Display the student's answer based on question type"""
        if obj.question.question_type == 'fill_in_blank':
            return obj.text_answer if obj.text_answer else '-'
        elif obj.selected_choice:
            return obj.selected_choice.choice_text
        return '-'
    get_answer.short_description = 'Student Answer'


@admin.register(GradeBook)
class GradeBookAdmin(admin.ModelAdmin):
    list_display = ['student', 'section', 'letter_grade', 'percentage', 'total_points_earned', 'total_points_possible', 'last_updated']
    list_filter = ['section__semester', 'section__course', 'letter_grade', 'last_updated']
    search_fields = ['student__profile__user__username', 'student__profile__user__first_name', 'student__profile__user__last_name', 'section__course__code']
    readonly_fields = [
        'assignment_total', 'assignment_earned', 'assignment_percentage',
        'quiz_total', 'quiz_earned', 'quiz_percentage',
        'exam_total', 'exam_earned', 'exam_percentage',
        'total_points_possible', 'total_points_earned', 
        'percentage', 'letter_grade', 'last_updated'
    ]
    fieldsets = (
        ('Student & Section', {
            'fields': ('section', 'student')
        }),
        ('Assignment Grades', {
            'fields': ('assignment_total', 'assignment_earned', 'assignment_percentage'),
            'classes': ('collapse',)
        }),
        ('Quiz Grades', {
            'fields': ('quiz_total', 'quiz_earned', 'quiz_percentage'),
            'classes': ('collapse',)
        }),
        ('Exam Grades', {
            'fields': ('exam_total', 'exam_earned', 'exam_percentage'),
            'classes': ('collapse',)
        }),
        ('Overall Grade', {
            'fields': ('total_points_possible', 'total_points_earned', 'percentage', 'letter_grade')
        }),
        ('Metadata', {
            'fields': ('last_updated',),
            'classes': ('collapse',)
        }),
    )
    actions = ['recalculate_grades']
    
    def recalculate_grades(self, request, queryset):
        """Recalculate grades for selected gradebook entries"""
        count = 0
        for gradebook in queryset:
            gradebook.calculate_totals()
            count += 1
        self.message_user(request, f"Successfully recalculated grades for {count} student(s).")
    recalculate_grades.short_description = "Recalculate selected grades"
