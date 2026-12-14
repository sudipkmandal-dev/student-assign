from django.contrib import admin
from django.contrib.auth.models import User
from .models import Profile

# প্রথমে Profile রেজিস্ট্রেশন remove করুন
try:
    admin.site.unregister(Profile)
except admin.sites.NotRegistered:
    pass

# Proxy Models
class TeacherProfile(Profile):
    class Meta:
        proxy = True
        verbose_name = "Teacher"
        verbose_name_plural = "Teachers"

class StudentProfile(Profile):
    class Meta:
        proxy = True
        verbose_name = "Student"
        verbose_name_plural = "Students"

# Base Admin Class
class BaseProfileAdmin(admin.ModelAdmin):
    search_fields = ("user__username", "user__first_name", "user__last_name")
    autocomplete_fields = ("user",)
    
    def get_full_name(self, obj):
        return obj.user.get_full_name() or obj.user.username
    get_full_name.short_description = "Full Name"

# Teacher Admin (approve লাগবে)
@admin.register(TeacherProfile)
class TeacherProfileAdmin(BaseProfileAdmin):
    list_display = ("user", "get_full_name", "is_approved")
    list_filter = ("is_approved",)
    exclude = ("role",)
    
    def get_queryset(self, request):
        return super().get_queryset(request).filter(role="TEACHER")
    
    def save_model(self, request, obj, form, change):
        obj.role = "TEACHER"
        if not change:
            obj.is_approved = False  # New teacher needs approval
        super().save_model(request, obj, form, change)
    
    def formfield_for_foreignkey(self, db_field, request, **kwargs):
        if db_field.name == "user":
            kwargs["queryset"] = User.objects.filter(profile__role="TEACHER")
        return super().formfield_for_foreignkey(db_field, request, **kwargs)

# Student Admin (approve লাগবে না)
@admin.register(StudentProfile)
class StudentProfileAdmin(BaseProfileAdmin):
    list_display = ("user", "get_full_name")  # is_approved দেখাবে না
    exclude = ("role", "is_approved")  # is_approved হাইড
    
    def get_queryset(self, request):
        return super().get_queryset(request).filter(role="STUDENT")
    
    def save_model(self, request, obj, form, change):
        obj.role = "STUDENT"
        if not change:
            obj.is_approved = True  # Auto approved
        super().save_model(request, obj, form, change)
    
    def formfield_for_foreignkey(self, db_field, request, **kwargs):
        if db_field.name == "user":
            kwargs["queryset"] = User.objects.filter(profile__role="STUDENT")
        return super().formfield_for_foreignkey(db_field, request, **kwargs)