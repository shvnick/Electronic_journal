from django.contrib.auth.models import AbstractUser
from django.db import models

class User(AbstractUser):
    ROLE_CHOICES = [
        ('student', 'Ученик'),
        ('teacher', 'Преподаватель'),
        ('admin', 'Администратор'),
    ]
    patronym = models.CharField(
        max_length=100,
        blank=True,
        verbose_name='Отчество'
    )
    role = models.CharField(
        max_length=20, 
        choices=ROLE_CHOICES, 
        default='student',
        verbose_name='Роль'
    )   
    grade = models.ForeignKey(
        'education.Grade', 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True,
        verbose_name='Класс'
    )    
    phone = models.CharField(
        max_length=20, 
        blank=True, 
        verbose_name='Телефон'
    )
    parent_name = models.CharField(
        max_length=100, 
        blank=True, 
        verbose_name='ФИО родителя'
    )
    parent_phone = models.CharField(
        max_length=20, 
        blank=True, 
        verbose_name='Телефон родителя'
    )
    birth_date = models.DateField(
        null=True, 
        blank=True, 
        verbose_name='Дата рождения'
    )
    address = models.TextField(
        blank=True, 
        verbose_name='Адрес'
    )
    specialization = models.CharField(
        max_length=200, 
        blank=True, 
        verbose_name='Род деятельности'
    )
    
    def __str__(self):
        full_name = f"{self.last_name or ''} {self.first_name or ''} {self.patronym or ''}".strip()
        if full_name:
            return f"{full_name} ({self.get_role_display()})"
        return f"{self.username} ({self.get_role_display()})"