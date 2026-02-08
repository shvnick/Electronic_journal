from django.db import models
from django.conf import settings

class Branch(models.Model):
    name = models.CharField(max_length=100, verbose_name="Название филиала")
    
    class Meta:
        verbose_name = "Филиал"
        verbose_name_plural = "Филиалы"
    
    def __str__(self):
        return self.name

class Subject(models.Model):
    name = models.CharField(max_length=100, verbose_name="Название предмета")
    
    class Meta:
        verbose_name = "Предмет"
        verbose_name_plural = "Предметы"
    
    def __str__(self):
        return self.name

class Grade(models.Model):
    name = models.CharField(max_length=10, verbose_name="Название класса")
    
    class Meta:
        verbose_name = "Класс"
        verbose_name_plural = "Классы"
    
    def __str__(self):
        return self.name

class WorkForm(models.Model):
    name = models.CharField(max_length=100, verbose_name="Название")
    short_name = models.CharField(max_length=50, verbose_name="Краткое наименование", blank=True)
    
    class Meta:
        verbose_name = "Форма работы"
        verbose_name_plural = "Формы работ"
    
    def __str__(self):
        return self.name

class AcademicPeriod(models.Model):
    name = models.CharField(max_length=100, verbose_name="Название периода")
    
    class Meta:
        verbose_name = "Параметр учебного года"
        verbose_name_plural = "Параметры учебного года"
        ordering = ['name']
    
    def __str__(self):
        return self.name
    
class StudyGroup(models.Model):
    COLOR_CHOICES = [
        ("#F14040", 'Красный'),
        ("#F19B40", 'Оранжевый'),
        ("#F1EE40", 'Желтый'),
        ("#4CF140", 'Зеленый'),
        ("#40F1BC", 'Бирюзовый'),
        ("#4040F1", 'Синий'),
        ("#9340F1", 'Фиолетовый'),
        ("#F140A7", 'Розовый'),
        ("#7E7676", 'Серый'),
    ]
    name = models.CharField(max_length=100, verbose_name="Название группы")
    description = models.TextField(blank=True, verbose_name="Описание")
    color = models.CharField(
        max_length=7, 
        choices=COLOR_CHOICES, 
        default='#45B7D1',
        verbose_name="Цвет группы"
    )
    
    teacher = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        limit_choices_to={'role': 'teacher'},
        verbose_name="Учитель"
    )

    branch = models.ForeignKey(
        Branch, 
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name="Филиал"
    )

    grade = models.ForeignKey(
        Grade,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name="Класс"
    )

    subject = models.ForeignKey(
        Subject, 
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name="Предмет"
    )
    
    academic_period = models.ForeignKey(
        AcademicPeriod,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name="Учебный период"
    )
    
    class Meta:
        verbose_name = "Учебная группа"
        verbose_name_plural = "Учебные группы"
    
    def __str__(self):
        return f"{self.name} ({self.subject})"

class Enrollment(models.Model):
    study_group = models.ForeignKey(StudyGroup, on_delete=models.CASCADE)
    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        limit_choices_to={'role': 'student'}
    )
    join_date = models.DateField(verbose_name="Дата вступления")
    leave_date = models.DateField(null=True, blank=True, verbose_name="Дата выхода")
    
    class Meta:
        verbose_name = "Участник группы"
        verbose_name_plural = "Участники групп"
        unique_together = ['study_group', 'student']
    
    def __str__(self):
        return f"{self.student} в {self.study_group}"

class Lesson(models.Model):
    study_group = models.ForeignKey(
        StudyGroup, 
        on_delete=models.CASCADE,
        related_name='lessons',
        verbose_name="Учебная группа"
    )
    topic = models.CharField(
        max_length=200, 
        verbose_name="Тема урока",
        default="Общая тема",
        blank=True
    )
    date = models.DateField(verbose_name="Дата урока")
    start_time = models.TimeField(verbose_name="Время начала")
    duration = models.IntegerField(verbose_name="Длительность (минуты)")
    homework = models.TextField(blank=True, verbose_name="Домашнее задание")
    work_form = models.ForeignKey(
        WorkForm,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name="Форма работы"
    )
    
    class Meta:
        verbose_name = "Урок"
        verbose_name_plural = "Уроки"
        ordering = ['date', 'start_time']
    
    def __str__(self):
        return f"{self.topic} ({self.date})"

class GradeRecord(models.Model):
    lesson = models.ForeignKey(
        Lesson,
        on_delete=models.CASCADE,
        related_name='grades',
        verbose_name="Урок",
        null=True,
        blank=True
    )
    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        limit_choices_to={'role': 'student'},
        verbose_name="Ученик"
    )
    study_group = models.ForeignKey(
        StudyGroup,
        on_delete=models.CASCADE,
        verbose_name="Учебная группа",
        null=True,
        blank=True
    )

    value = models.CharField(max_length=10, verbose_name="Оценка")
    is_final = models.BooleanField(default=False, verbose_name="Итоговая оценка")

    class Meta:
        verbose_name = "Оценка"
        verbose_name_plural = "Оценки"
        unique_together = [
            ['lesson', 'student'],
            ['student', 'study_group', 'is_final'],
        ]
    
    def __str__(self):
        return f"{self.student}: {self.value}"
