from django.db import models
from accounts.models import CustomUser


class JobSeekerProfile(models.Model):
    class Gender(models.TextChoices):
        MALE = "male", "Kişi"
        FEMALE = "female", "Qadın"

    user = models.OneToOneField(
        CustomUser, on_delete=models.CASCADE, related_name="jobseeker_profile"
    )
    profession = models.CharField(max_length=255, blank=True)
    city = models.CharField(max_length=100, blank=True)
    age = models.IntegerField(null=True, blank=True)
    gender = models.CharField(max_length=10, choices=Gender.choices, blank=True)
    skills = models.JSONField(default=list, blank=True)
    photo = models.ImageField(upload_to="jobseekers/", blank=True, null=True)
    experience = models.CharField(max_length=100, blank=True)
    education = models.TextField(blank=True)
    languages = models.JSONField(default=list, blank=True)
    cv_file = models.FileField(upload_to="cvs/", blank=True, null=True)
    is_visible = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user.get_full_name() or self.user.email} - {self.profession}"
