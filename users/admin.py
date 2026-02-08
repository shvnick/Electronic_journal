# users/admin.py
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User

@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ('username', 'email', 'first_name', 'last_name', 'grade', 'role', 'phone', 'is_staff')
    list_filter = ('grade', 'role', 'is_staff', 'is_superuser')
    
    fieldsets = UserAdmin.fieldsets + (
        ('Дополнительная информация', {
            'fields': ('role', 'grade', 'phone')
        }),
        ('Данные ученика', {
            'fields': ('parent_name', 'parent_phone', 'birth_date', 'address'),
            'classes': ('collapse',),
        }),
        ('Данные преподавателя', {
            'fields': ('specialization',),
            'classes': ('collapse',),
        }),
    )
    
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Дополнительная информация', {
            'fields': ('role', 'grade', 'email', 'phone')
        }),
    )