from django.contrib import admin
from .models import Category, Job, JobApplication, SavedJob

admin.site.register(Category)
admin.site.register(Job)
admin.site.register(JobApplication)
admin.site.register(SavedJob)
