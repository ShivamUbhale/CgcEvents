from django.db import models
from django.contrib.auth.models import User


class StudentProfile(models.Model):
    """Extended profile for student users."""

    YEAR_CHOICES = [
        ('1', '1st Year'),
        ('2', '2nd Year'),
        ('3', '3rd Year'),
        ('4', '4th Year'),
        ('5', '5th Year'),
        ('alumni', 'Alumni'),
    ]

    user = models.OneToOneField(
        User, on_delete=models.CASCADE, related_name='student_profile'
    )
    mobile = models.CharField(max_length=15)
    college_name = models.CharField(max_length=200, default='CGC')
    department = models.CharField(max_length=100)
    year = models.CharField(max_length=10, choices=YEAR_CHOICES)
    profile_picture = models.ImageField(
        upload_to='profiles/', blank=True, null=True
    )
    bio = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Student Profile'
        verbose_name_plural = 'Student Profiles'

    def __str__(self):
        return f"{self.user.get_full_name()} — {self.college_name}"

    @property
    def full_name(self):
        return self.user.get_full_name()

    @property
    def registered_events_count(self):
        return self.user.event_registrations.count()
