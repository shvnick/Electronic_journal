from django.http import JsonResponse
from datetime import timedelta
from django.utils import timezone
from django.contrib import messages
from django.shortcuts import render, get_object_or_404, redirect
from django.views.decorators.http import require_POST

from users.models import User
from .forms import LessonForm, StudyGroupForm, EnrollmentForm, LessonFormEdit, AddStudentForm
from .models import StudyGroup, Lesson, Enrollment, Branch, Grade, Subject, WorkForm, GradeRecord, AcademicPeriod

from django.contrib.auth.decorators import login_required
from users.decorators import admin_required

@login_required
def education_home(request):
    if request.user.role == 'teacher':
        groups = StudyGroup.objects.filter(teacher=request.user).select_related(
            'teacher', 'subject', 'grade', 'branch', 'academic_period'
        )
    elif request.user.role == 'student':
        groups = StudyGroup.objects.filter(
            enrollment__student=request.user,
            enrollment__leave_date__isnull=True
        ).select_related(
            'teacher', 'subject', 'grade', 'branch', 'academic_period'
        ).distinct()
    else:
        groups = StudyGroup.objects.all().select_related(
            'teacher', 'subject', 'grade', 'branch', 'academic_period'
        )
    
    branch_id = request.GET.get('branch')
    subject_id = request.GET.get('subject')
    grade_id = request.GET.get('grade')
    period_id = request.GET.get('period')
    
    if branch_id:
        groups = groups.filter(branch_id=branch_id)
    if subject_id:
        groups = groups.filter(subject_id=subject_id)
    if grade_id:
        groups = groups.filter(grade_id=grade_id)
    if period_id:
        groups = groups.filter(academic_period_id=period_id)
    
    branches = Branch.objects.all()
    subjects = Subject.objects.all()
    grades = Grade.objects.all()
    periods = AcademicPeriod.objects.all()
    
    context = {
        'title': 'Учебные группы',
        'groups': groups,
        'branches': branches,
        'subjects': subjects,
        'grades': grades,
        'periods': periods,
        'selected_branch': branch_id,
        'selected_subject': subject_id,
        'selected_grade': grade_id,
        'selected_period': period_id,
    }
    return render(request, 'education/education_home.html', context)

@admin_required
def management_dashboard(request):
    context = {
        'branches': Branch.objects.all(),
        'subjects': Subject.objects.all(),
        'workforms': WorkForm.objects.all(),
        'grades': Grade.objects.all(),
        'academic_periods': AcademicPeriod.objects.all(),
        'title': 'Панель управления'
    }
    return render(request, 'education/management/dashboard.html', context)

#УЧЕБНЫЕ ГРУППЫ

@login_required
def create_study_group(request):
    if request.method == 'POST':
        form = StudyGroupForm(request.POST)
        if form.is_valid():
            group = form.save(commit=False)
            
            if request.user.role == 'teacher':
                group.teacher = request.user
            
            group.save()
            messages.success(request, f'Учебная группа "{group.name}" успешно создана!')
            return redirect('education:study_group_detail', group_id=group.id)
    else:
        form = StudyGroupForm()
        if request.user.role == 'teacher':
            form.fields['teacher'].initial = request.user
    
    context = {
        'form': form,
        'title': 'Создание учебной группы'
    }
    return render(request, 'education/create_study_group.html', context)

@login_required
def study_group_detail(request, group_id):
    group = get_object_or_404(
        StudyGroup.objects.select_related('teacher', 'subject', 'grade', 'branch'),
        id=group_id
    )

    all_enrollments = Enrollment.objects.filter(study_group=group).select_related('student')
    active_enrollments = all_enrollments.filter(leave_date__isnull=True)
    inactive_enrollments = all_enrollments.filter(leave_date__isnull=False)
    all_lessons = Lesson.objects.filter(study_group=group).order_by('-date')
    
    student_grades = []
    student_stats = {
        'final_grade': None,
        'average_grade': None,
        'absences_count': 0,
        'total_grades': 0
    }

    final_grade_for_student = None
    
    if request.user.role == 'student':
        final_grade_record = GradeRecord.objects.filter(
            student=request.user,
            study_group=group,
            is_final=True
        ).first()
        
        if final_grade_record:
            final_grade_for_student = final_grade_record.value
        
        lessons = Lesson.objects.filter(study_group=group)
        grade_records = GradeRecord.objects.filter(
            student=request.user,
            lesson__in=lessons
        ).select_related('lesson', 'lesson__work_form')
        
        numeric_grades = []

        for record in grade_records:
            student_grades.append({
                'lesson': record.lesson,
                'value': record.value,
                'date': record.lesson.date,
                'topic': record.lesson.topic,
                'start_time': record.lesson.start_time,
                'duration': record.lesson.duration,
                'homework': record.lesson.homework,
                'work_form': record.lesson.work_form
            })
        
            grade_value = record.value

            if grade_value and grade_value.lower() in ['н', 'n']:
                student_stats['absences_count'] += 1
        
            try:
                numeric_grade = float(grade_value)
                numeric_grades.append(numeric_grade)
            except (ValueError, TypeError):
                pass
    
        student_stats['final_grade'] = final_grade_for_student
    
        if numeric_grades:
            student_stats['average_grade'] = round(sum(numeric_grades) / len(numeric_grades), 2)
            student_stats['total_grades'] = len(numeric_grades)

    context = {
        'group': group,
        'active_enrollments': active_enrollments,
        'inactive_enrollments': inactive_enrollments,
        'all_lessons': all_lessons,
        'student_grades': student_grades,
        'student_stats': student_stats,
        'final_grade_for_student': final_grade_for_student,
        'title': f'{group.name}',
        'now': timezone.now(),
    }
    return render(request, 'education/study_group_detail.html', context)

@login_required
def study_group_settings(request, group_id):
    study_group = get_object_or_404(StudyGroup, id=group_id)
    
    if request.method == 'POST':
        post_data = request.POST.copy()
        
        if request.user.role == 'teacher':
            post_data['teacher'] = request.user.id
        
        form = StudyGroupForm(post_data, instance=study_group)
        
        if form.is_valid():
            form.save()
            messages.success(request, 'Настройки группы успешно обновлены!')
            return redirect('education:study_group_detail', group_id=group_id)
    else:
        form = StudyGroupForm(instance=study_group)
    
    context = {
        'form': form,
        'study_group': study_group,
        'title': f'Настройки группы - {study_group.name}'
    }
    return render(request, 'education/study_group_settings.html', context)

@login_required
def delete_study_group(request, group_id):
    study_group = get_object_or_404(StudyGroup, id=group_id)
    
    if request.method == 'POST':
        group_name = study_group.name
        study_group.delete()
        messages.success(request, f'Учебная группа "{group_name}" успешно удалена!')
        return redirect('education:education_home')
    
    context = {
        'study_group': study_group,
        'title': f'Удаление группы - {study_group.name}'
    }
    return render(request, 'education/delete_study_group.html', context)

@login_required
def copy_study_group(request, group_id):
    original_group = get_object_or_404(StudyGroup, id=group_id)
    
    new_group = StudyGroup.objects.create(
        name=f"Копия: {original_group.name}",
        description=original_group.description,
        color=original_group.color,
        teacher=original_group.teacher,
        branch=original_group.branch,
        grade=None,
        subject=original_group.subject,
        academic_period=original_group.academic_period,
    )
    
    lessons = Lesson.objects.filter(study_group=original_group)
    for lesson in lessons:
        Lesson.objects.create(
            study_group=new_group,
            topic=lesson.topic,
            date=lesson.date,
            start_time=lesson.start_time,
            duration=lesson.duration,
            homework=lesson.homework,
            work_form=lesson.work_form,
        )
    
    messages.success(request, f'Учебная группа "{original_group.name}" успешно скопирована!')
    return redirect('education:study_group_detail', group_id=new_group.id)

#МЕМБЕРЫ

@login_required
def add_student_to_group(request, group_id):
    study_group = get_object_or_404(StudyGroup, id=group_id)
    
    if request.method == 'POST':
        form = AddStudentForm(request.POST)
        if form.is_valid():
            student = form.cleaned_data['student']
            join_date = form.cleaned_data['join_date']
            
            if Enrollment.objects.filter(study_group=study_group, student=student).exists():
                messages.error(request, 'Этот ученик уже в группе!')
            else:
                Enrollment.objects.create(
                    study_group=study_group,
                    student=student,
                    join_date=join_date
                )
                messages.success(request, f'Ученик {student} добавлен в группу!')
                return redirect('education:study_group_detail', group_id=group_id)
    else:
        form = AddStudentForm()
    
    context = {
        'form': form,
        'study_group': study_group,
        'title': f'Добавить ученика - {study_group.name}'
    }
    return render(request, 'education/add_student.html', context)

@login_required
def edit_enrollment(request, group_id, enrollment_id):
    study_group = get_object_or_404(StudyGroup, id=group_id)
    enrollment = get_object_or_404(Enrollment, id=enrollment_id, study_group=study_group)
    
    if request.method == 'POST':
        form = EnrollmentForm(request.POST, instance=enrollment)
        if form.is_valid():
            form.save()
            messages.success(request, 'Данные участника обновлены!')
            return redirect('education:study_group_detail', group_id=group_id)
    else:
        form = EnrollmentForm(instance=enrollment)
    
    context = {
        'form': form,
        'study_group': study_group,
        'enrollment': enrollment,
        'title': f'Редактирование участника - {study_group.name}'
    }
    return render(request, 'education/edit_enrollment.html', context)

@login_required
def delete_student_from_group(request, group_id, enrollment_id):
    study_group = get_object_or_404(StudyGroup, id=group_id)
    enrollment = get_object_or_404(Enrollment, id=enrollment_id, study_group=study_group)
    
    student_name = enrollment.student.get_full_name() or enrollment.student.username
    enrollment.delete()
    
    messages.success(request, f'Ученик {student_name} удален из группы')
    return redirect('education:study_group_detail', group_id=group_id)

#УРОКИ

@login_required
def create_lesson(request, group_id):
    study_group = get_object_or_404(StudyGroup, id=group_id)
    
    if request.method == 'POST':
        form = LessonForm(request.POST)
        if form.is_valid():
            day_of_week = int(form.cleaned_data['day_of_week'])
            start_date = form.cleaned_data['start_date']
            end_date = form.cleaned_data['end_date']
            start_time = form.cleaned_data['start_time']
            duration = form.cleaned_data['duration']
            
            created_count = 0
            current_date = start_date
            
            while current_date <= end_date:
                if current_date.weekday() == day_of_week:
                    lesson = Lesson(
                        study_group=study_group,
                        topic="Общая тема",
                        date=current_date,
                        start_time=start_time,
                        duration=duration,
                        work_form=None
                    )
                    lesson.save()
                    created_count += 1
                
                current_date += timedelta(days=1)
            
            messages.success(request, f'Успешно создано {created_count} уроков!')
            return redirect('education:study_group_detail', group_id=group_id)
    else:
        initial_data = {
            'start_date': timezone.now().date(),
            'end_date': timezone.now().date() + timedelta(days=30),
            'duration': 45,
        }
        form = LessonForm(initial=initial_data)
    
    context = {
        'form': form,
        'study_group': study_group,
        'title': f'Добавление уроков - {study_group.name}'
    }
    return render(request, 'education/create_lesson.html', context)

@login_required
def delete_lesson(request, group_id, lesson_id):
    study_group = get_object_or_404(StudyGroup, id=group_id)
    lesson = get_object_or_404(Lesson, id=lesson_id, study_group=study_group)
    
    lesson.delete()
    
    messages.success(request, f'Урок удален!')
    return redirect('education:study_group_detail', group_id=group_id)

@login_required
def edit_lesson(request, group_id, lesson_id):
    study_group = get_object_or_404(StudyGroup, id=group_id)
    lesson = get_object_or_404(Lesson, id=lesson_id, study_group=study_group)
    
    if request.method == 'POST':
        form = LessonFormEdit(request.POST, instance=lesson)
        if form.is_valid():
            form.save()
            messages.success(request, 'Урок успешно обновлен!')
            return redirect('education:study_group_detail', group_id=group_id)
    else:
        form = LessonFormEdit(instance=lesson)
    
    context = {
        'form': form,
        'study_group': study_group,
        'lesson': lesson,
        'title': f'Редактирование урока - {study_group.name}'
    }
    return render(request, 'education/edit_lesson.html', context)

@login_required
def group_lessons(request, group_id):
    group = get_object_or_404(StudyGroup, id=group_id)
    lessons = Lesson.objects.filter(study_group=group).order_by('-date')
    
    context = {
        'group': group,
        'lessons': lessons,
        'title': f'Уроки - {group.name}'
    }
    return render(request, 'education/group_lessons.html', context)

#ЖУРНАЛ ОЦЕНОК

@login_required
def grade_journal(request, group_id):
    group = get_object_or_404(
        StudyGroup.objects.select_related('teacher', 'subject'),
        id=group_id
    )
    
    enrollments = Enrollment.objects.filter(
        study_group=group,
        leave_date__isnull=True
    ).select_related('student')
    
    lessons = Lesson.objects.filter(study_group=group).order_by('date')
    
    student_grades = []
    
    for enrollment in enrollments:
        grade_records = GradeRecord.objects.filter(
            student=enrollment.student,
            lesson__in=lessons
        ).select_related('lesson')
        
        grades_dict = {}
        numeric_grades = []
        absences_count = 0
        
        for record in grade_records:
            if not record.is_final:
                grade_value = record.value
                grades_dict[record.lesson_id] = grade_value
                
                if grade_value and grade_value.lower() in ['н', 'n']:
                    absences_count += 1
                
                try:
                    numeric_grade = float(grade_value)
                    numeric_grades.append(numeric_grade)
                except ValueError:
                    pass
        
        lesson_grades = {}
        for lesson in lessons:
            lesson_grades[lesson.id] = grades_dict.get(lesson.id, '-')
        
        average_grade = None
        if numeric_grades:
            average_grade = sum(numeric_grades) / len(numeric_grades)
        
        final_grade_record = GradeRecord.objects.filter(
            student=enrollment.student,
            study_group=group, 
            is_final=True
        ).first()
        final_grade = final_grade_record.value if final_grade_record else None
        
        student_data = {
            'enrollment': enrollment,
            'grades': lesson_grades,
            'average_grade': round(average_grade, 2) if average_grade else None,
            'final_grade': final_grade,
            'has_grades': bool(numeric_grades),
            'absences_count': absences_count,
        }
        student_grades.append(student_data)
    
    context = {
        'group': group,
        'enrollments': enrollments,
        'lessons': lessons,
        'student_grades': student_grades,
        'title': f'Журнал оценок - {group.name}'
    }
    return render(request, 'education/grade_journal.html', context)

@login_required
@require_POST
def save_grade(request):
    try:
        student_id = request.POST.get('student_id')
        lesson_id = request.POST.get('lesson_id')
        group_id = request.POST.get('group_id')
        value = request.POST.get('value')
        is_final = request.POST.get('is_final', 'false') == 'true'
        
        if not value or value.strip() == '':
            if is_final:
                GradeRecord.objects.filter(
                    student_id=student_id,
                    study_group_id=group_id,
                    is_final=True
                ).delete()
            else:
                GradeRecord.objects.filter(
                    student_id=student_id,
                    lesson_id=lesson_id
                ).delete()
            return JsonResponse({'status': 'success', 'action': 'deleted'})
        
        if is_final:
            lesson_id = None if lesson_id == 'final' else lesson_id
            
            GradeRecord.objects.filter(
                student_id=student_id,
                study_group_id=group_id,
                is_final=True
            ).delete()
            
            GradeRecord.objects.create(
                student_id=student_id,
                lesson_id=lesson_id,
                study_group_id=group_id,
                value=value.strip(),
                is_final=True
            )
            return JsonResponse({'status': 'success', 'action': 'created'})
        else:
            grade_record, created = GradeRecord.objects.update_or_create(
                student_id=student_id,
                lesson_id=lesson_id,
                defaults={'value': value.strip(), 'is_final': False}
            )
            action = 'created' if created else 'updated'
            return JsonResponse({'status': 'success', 'action': action})
        
    except Exception as e:
        return JsonResponse({'status': 'error', 'message': str(e)})

#КЛАСС

@login_required
def grades_list(request):
    grades = Grade.objects.all().prefetch_related('user_set')
    
    grades_with_data = []
    for grade in grades:
        student_count = grade.user_set.filter(role='student').count()
        
        grades_with_data.append({
            'grade': grade,
            'student_count': student_count,
        })
    
    context = {
        'grades_with_data': grades_with_data,
        'title': 'Классы'
    }
    return render(request, 'education/grades/list.html', context)

@login_required
def grade_detail(request, grade_id):
    grade = get_object_or_404(Grade, id=grade_id)  
    students = User.objects.filter(grade=grade, role='student').order_by('last_name', 'first_name')
    
    context = {
        'grade': grade,
        'students': students,
        'title': f'Класс {grade.name}'
    }
    return render(request, 'education/grades/detail.html', context)

@admin_required
def add_student_to_grade(request, grade_id):
    grade = get_object_or_404(Grade, id=grade_id)
    
    if request.method == 'POST':
        student_id = request.POST.get('student_id')
        student = get_object_or_404(User, id=student_id, role='student')
        
        student.grade = grade
        student.save()
        
        study_groups = StudyGroup.objects.filter(grade=grade)
        for group in study_groups:
            Enrollment.objects.get_or_create(
                study_group=group,
                student=student,
                defaults={'join_date': timezone.now().date()}
            )
        
        messages.success(request, f'Ученик {student.get_full_name()} добавлен в класс!')
        return redirect('education:grade_detail', grade_id=grade_id)
    
    students_without_grade = User.objects.filter(role='student', grade__isnull=True)
    
    context = {
        'grade': grade,
        'students_without_grade': students_without_grade,
        'title': f'Добавить ученика в класс {grade.name}'
    }
    return render(request, 'education/grades/add_student.html', context)

@admin_required
def remove_student_from_grade(request, grade_id, student_id):
    grade = get_object_or_404(Grade, id=grade_id)
    student = get_object_or_404(User, id=student_id, role='student')
    
    if request.method == 'POST':
        student.grade = None
        student.save()
        
        study_groups = StudyGroup.objects.filter(grade=grade)
        for group in study_groups:
            Enrollment.objects.filter(study_group=group, student=student).delete()
        
        messages.success(request, f'Ученик {student.get_full_name()} удален из класса!')
        return redirect('education:grade_detail', grade_id=grade_id)
    
    context = {
        'grade': grade,
        'student': student,
        'title': f'Удаление ученика из класса {grade.name}'
    }
    return render(request, 'education/grades/remove_student.html', context)

#ПАНЕЛЬ УПРАВЛЕНИЯ ДАШБОАРД

@admin_required
@require_POST
def add_branch(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        if name:
            Branch.objects.create(name=name)
            return JsonResponse({'status': 'success'})
    return JsonResponse({'status': 'error'})

@admin_required
@require_POST
def add_subject(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        if name:
            Subject.objects.create(name=name)
            return JsonResponse({'status': 'success'})
    return JsonResponse({'status': 'error'})

@admin_required
@require_POST
def add_workform(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        short_name = request.POST.get('short_name', '')
        if name:
            WorkForm.objects.create(name=name, short_name=short_name)
            return JsonResponse({'status': 'success'})
    return JsonResponse({'status': 'error'})

@admin_required
@require_POST
def add_grade(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        if name:
            Grade.objects.create(name=name)
            return JsonResponse({'status': 'success'})
    return JsonResponse({'status': 'error'})

@admin_required
@require_POST
def add_academic_period(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        if name:
            AcademicPeriod.objects.create(name=name)
            return JsonResponse({'status': 'success'})
    return JsonResponse({'status': 'error'})

@admin_required
@require_POST
def edit_branch(request, branch_id):
    branch = get_object_or_404(Branch, id=branch_id)
    branch.name = request.POST.get('name', '').strip()
    branch.save()
    return JsonResponse({'status': 'success'})

@admin_required
@require_POST
def edit_subject(request, subject_id):
    subject = get_object_or_404(Subject, id=subject_id)
    subject.name = request.POST.get('name', '').strip()
    subject.save()
    return JsonResponse({'status': 'success'})

@admin_required
@require_POST
def edit_workform(request, workform_id):
    workform = get_object_or_404(WorkForm, id=workform_id)
    workform.name = request.POST.get('name', '').strip()
    workform.short_name = request.POST.get('short_name', '').strip()
    workform.save()
    return JsonResponse({'status': 'success'})

@admin_required
@require_POST
def edit_grade(request, grade_id):
    grade = get_object_or_404(Grade, id=grade_id)
    grade.name = request.POST.get('name', '').strip()
    grade.save()
    return JsonResponse({'status': 'success'})

@admin_required
@require_POST
def edit_academic_period(request, period_id):
    period = get_object_or_404(AcademicPeriod, id=period_id)
    period.name = request.POST.get('name', '').strip()
    period.save()
    return JsonResponse({'status': 'success'})

@admin_required
@require_POST
def delete_branch(request, branch_id):
    branch = get_object_or_404(Branch, id=branch_id)
    branch.delete()
    return JsonResponse({'status': 'success'})

@admin_required
@require_POST
def delete_subject(request, subject_id):
    subject = get_object_or_404(Subject, id=subject_id)
    subject.delete()
    return JsonResponse({'status': 'success'})

@admin_required
@require_POST
def delete_workform(request, workform_id):
    workform = get_object_or_404(WorkForm, id=workform_id)
    workform.delete()
    return JsonResponse({'status': 'success'})

@admin_required
@require_POST
def delete_grade(request, grade_id):
    grade = get_object_or_404(Grade, id=grade_id)
    grade.delete()
    return JsonResponse({'status': 'success'})

@admin_required
@require_POST
def delete_academic_period(request, period_id):
    period = get_object_or_404(AcademicPeriod, id=period_id)
    period.delete()
    return JsonResponse({'status': 'success'})