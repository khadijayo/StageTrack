from django.contrib import admin
from .models import CompanyProfile, UniversityAnnouncement, UniversityCompanyPartnership, UniversityProfile, UniversityRepresentative

admin.site.register(CompanyProfile)
admin.site.register(UniversityProfile)
admin.site.register(UniversityCompanyPartnership)


@admin.register(UniversityRepresentative)
class UniversityRepresentativeAdmin(admin.ModelAdmin):
    list_display = ("user", "university", "status", "verified_at", "verified_by")
    list_filter = ("status", "university")
    search_fields = ("user__email", "university__name")
    readonly_fields = ("created_at",)


@admin.register(UniversityAnnouncement)
class UniversityAnnouncementAdmin(admin.ModelAdmin):
    list_display = ("title", "university", "author", "status", "published_at")
    list_filter = ("status", "university")
    search_fields = ("title", "content", "university__name")
