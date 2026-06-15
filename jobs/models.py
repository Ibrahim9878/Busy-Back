from django.db import models
from django.utils.text import slugify
from accounts.models import CustomUser


class Category(models.Model):
    name = models.CharField(max_length=100)
    slug = models.SlugField(unique=True)
    color = models.CharField(max_length=100, blank=True)
    icon = models.CharField(max_length=50, blank=True)
    image = models.ImageField(upload_to="categories/", blank=True, null=True)
    order = models.IntegerField(default=0)

    class Meta:
        verbose_name_plural = "categories"
        ordering = ["order"]

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class Job(models.Model):
    class JobType(models.TextChoices):
        FULL_TIME = "full-time", "Full-time"
        PART_TIME = "part-time", "Part-time"
        REMOTE = "remote", "Remote"
        FREELANCE = "freelance", "Freelance"

    title = models.CharField(max_length=255)
    slug = models.SlugField(unique=True, blank=True)
    company = models.ForeignKey(
        "companies.Company", on_delete=models.CASCADE, related_name="jobs"
    )
    category = models.ForeignKey(
        Category, on_delete=models.SET_NULL, null=True, related_name="jobs"
    )
    location = models.CharField(max_length=100)
    salary_min = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    salary_max = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    salary_text = models.CharField(max_length=100, blank=True)
    type = models.CharField(max_length=20, choices=JobType.choices, default=JobType.FULL_TIME)
    experience = models.CharField(max_length=100, blank=True)
    description = models.TextField()
    requirements = models.JSONField(default=list, blank=True)
    about_company = models.TextField(blank=True)
    is_premium = models.BooleanField(default=False)
    is_high_salary = models.BooleanField(default=False)
    is_volunteer = models.BooleanField(default=False)
    views_count = models.IntegerField(default=0)
    created_by = models.ForeignKey(
        CustomUser, on_delete=models.CASCADE, related_name="jobs"
    )
    likes = models.ManyToManyField(
        CustomUser, related_name="liked_jobs", blank=True
    )
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def save(self, *args, **kwargs):
        if not self.slug:
            base = slugify(self.title)
            slug = base
            counter = 1
            while Job.objects.filter(slug=slug).exists():
                slug = f"{base}-{counter}"
                counter += 1
            self.slug = slug
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title


class JobApplication(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "Gözləyən"
        REVIEWED = "reviewed", "Baxıldı"
        REJECTED = "rejected", "Rədd edildi"
        ACCEPTED = "accepted", "Qəbul edildi"

    job = models.ForeignKey(Job, on_delete=models.CASCADE, related_name="applications")
    applicant = models.ForeignKey(
        CustomUser, on_delete=models.CASCADE, related_name="applications"
    )
    cover_letter = models.TextField(blank=True)
    cv_file = models.FileField(upload_to="cvs/", blank=True, null=True)
    status = models.CharField(
        max_length=20, choices=Status.choices, default=Status.PENDING
    )
    applied_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-applied_at"]
        unique_together = ["job", "applicant"]

    def __str__(self):
        return f"{self.applicant.email} - {self.job.title}"


class SavedJob(models.Model):
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name="saved_jobs")
    job = models.ForeignKey(Job, on_delete=models.CASCADE, related_name="saved_by")
    saved_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ["user", "job"]

    def __str__(self):
        return f"{self.user.email} - {self.job.title}"
