from django.contrib import admin
from .models import ConsentHistory, Placement, PlacementConsent

admin.site.register(Placement)
admin.site.register(PlacementConsent)
admin.site.register(ConsentHistory)
