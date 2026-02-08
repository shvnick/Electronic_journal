from django.db.models.signals import post_save
from django.dispatch import receiver
from django.utils import timezone
from .models import StudyGroup, Enrollment
from users.models import User

@receiver(post_save, sender=StudyGroup)
def auto_enroll(sender, instance, created, **kwargs):
    if instance.grade:
        students = User.objects.filter(role='student', grade=instance.grade)
        if not created:  
            old_enrollments = Enrollment.objects.filter(study_group=instance)
            old_enrollments.delete()
        
        for student in students:
            enrollment, created = Enrollment.objects.get_or_create(
                study_group=instance,
                student=student,
                defaults={'join_date': timezone.now().date()}
            )

@receiver(post_save, sender=User)
def auto_enroll_student_to_study_groups(sender, instance, created, **kwargs):
    if instance.role == 'student' and instance.grade:
        print(f"Обновление ученика {instance}, класс: {instance.grade}")
        
        study_groups = StudyGroup.objects.filter(grade=instance.grade)
        
        for group in study_groups:
            enrollment, created = Enrollment.objects.get_or_create(
                study_group=group,
                student=instance,
                defaults={'join_date': timezone.now().date()}
            )
            if created:
                print(f"  Добавлен в группу: {group.name}")