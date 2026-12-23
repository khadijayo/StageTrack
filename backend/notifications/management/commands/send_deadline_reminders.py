from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from applications.models import Application
from notifications.models import Notification
from opportunities.models import Opportunity
from opportunities.models import SavedOpportunity


class Command(BaseCommand):
    help = "Notify applicants and students who saved offers approaching their deadlines."

    def add_arguments(self, parser):
        parser.add_argument("--days", type=int, default=3, help="Look ahead this many days.")

    def handle(self, *args, **options):
        now = timezone.now()
        cutoff = now + timedelta(days=max(1, options["days"]))
        offers = Opportunity.objects.filter(
            status=Opportunity.Status.PUBLISHED,
            application_deadline__gte=now,
            application_deadline__lte=cutoff,
        ).select_related("company__user")
        sent = 0
        for offer in offers:
            recipient_ids = set(SavedOpportunity.objects.filter(opportunity=offer).values_list("student__user_id", flat=True))
            recipient_ids.update(
                Application.objects.filter(opportunity=offer).exclude(status__in=(Application.Status.WITHDRAWN, Application.Status.REJECTED)).values_list("student__user_id", flat=True)
            )
            recipient_ids.add(offer.company.user_id)
            for user_id in recipient_ids:
                _, created = Notification.objects.get_or_create(
                    user_id=user_id,
                    dedupe_key=f"deadline:{offer.pk}:user:{user_id}",
                    defaults={
                        "category": "DEADLINE",
                        "target_url": f"/opportunities/{offer.pk}/",
                        "title": "Application deadline approaching",
                        "message": f"The deadline for {offer.title} is {offer.application_deadline.isoformat()}.",
                    },
                )
                sent += int(created)
        self.stdout.write(self.style.SUCCESS(f"Created {sent} deadline reminder(s)."))
