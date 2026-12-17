from django.contrib import admin
from .models import StudentExperience, StudentProfile, StudentProject

admin.site.register(StudentProfile)
admin.site.register(StudentProject)
admin.site.register(StudentExperience)
