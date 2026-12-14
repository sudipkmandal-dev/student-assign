from django.db import models
from django.contrib.auth.models import User

class Profile(models.Model):
    ROLE_CHOICES = (
        ('ADMIN', 'Admin'),
        ('TEACHER', 'Teacher'),
        ('STUDENT', 'Student'),
    )
    
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='STUDENT')
    phone = models.CharField(max_length=15, blank=True)
    profile_picture = models.ImageField(upload_to='profile_pictures/', blank=True, null=True)
    is_approved = models.BooleanField(default=False)
    
    def __str__(self):
        
        full_name = self.user.get_full_name()
        if full_name:
            return f"{full_name} ({self.get_role_display()})"
        return f"{self.user.username} ({self.get_role_display()})"
    
    class Meta:
        verbose_name = "Profile"
        verbose_name_plural = "Profiles"