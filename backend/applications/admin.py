from django.contrib import admin
from .models import Application, ApplicationDocument, ApplicationStatusHistory

admin.site.register(Application)
admin.site.register(ApplicationDocument)
admin.site.register(ApplicationStatusHistory)
