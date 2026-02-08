from django.contrib import admin
from .models import (
    Branch, Subject, Grade, WorkForm, 
    StudyGroup, Enrollment, Lesson, GradeRecord, AcademicPeriod
)

@admin.register(Branch)
class BranchAdmin(admin.ModelAdmin):
    list_display = ('name',)
    search_fields = ('name',)

@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display = ('name',)
    search_fields = ('name',)

@admin.register(Grade)
class GradeAdmin(admin.ModelAdmin):
    list_display = ('name',)
    search_fields = ('name',)

@admin.register(WorkForm)
class WorkFormAdmin(admin.ModelAdmin):
    list_display = ('name', 'short_name')
    search_fields = ('name', 'short_name')

@admin.register(StudyGroup)
class StudyGroupAdmin(admin.ModelAdmin):
    list_display = ('name', 'subject', 'teacher', 'grade', 'branch', 'color')
    list_filter = ('subject', 'grade', 'branch')
    search_fields = ('name', 'subject__name')

@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):
    list_display = ('student', 'study_group', 'join_date', 'leave_date')
    list_filter = ('study_group', 'join_date')
    search_fields = ('student__username', 'study_group__name')

@admin.register(Lesson)
class LessonAdmin(admin.ModelAdmin):
    list_display = ('topic', 'study_group', 'date', 'start_time')
    list_filter = ('date', 'study_group')
    search_fields = ('topic', 'study_group__name')

@admin.register(GradeRecord)
class GradeRecordAdmin(admin.ModelAdmin):
    list_display = ('student', 'lesson', 'study_group', 'value', 'is_final')
    list_filter = ('is_final', 'study_group', 'value')
    search_fields = ('student__username', 'lesson__topic', 'study_group__name')

@admin.register(AcademicPeriod)
class AcademicPeriodAdmin(admin.ModelAdmin):
    list_display = ('name',)
    search_fields = ('name',)