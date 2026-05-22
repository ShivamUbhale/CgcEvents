from django.db.models.signals import post_save
from django.contrib.auth.models import User
from django.dispatch import receiver
from .models import StudentProfile


@receiver(post_save, sender=User)
def create_or_update_student_profile(sender, instance, created, **kwargs):
    """Automatically create a StudentProfile when a new User is created."""
    if created:
        StudentProfile.objects.get_or_create(
            user=instance,
            defaults={
                'mobile': '',
                'college_name': 'CGC',
                'department': '',
                'year': '1',
            }
        )
