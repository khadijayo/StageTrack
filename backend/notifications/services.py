from opportunities.services import calculate_skill_match, check_eligibility
from profiles.models import StudentProfile
from .models import Notification


def notify_students_of_matching_opportunity(opportunity):
    """Notify eligible students whose skills overlap a newly published offer."""
    for student in StudentProfile.objects.select_related("user", "country", "degree_level", "specialty", "university").prefetch_related("skills"):
        if not check_eligibility(student, opportunity)["eligible"]:
            continue
        match = calculate_skill_match(student, opportunity)
        if opportunity.required_skills.exists() and not match["matched_skills"]:
            continue
        Notification.objects.get_or_create(
            user=student.user,
            category="MATCH",
            target_url=f"/opportunities/{opportunity.pk}/",
            defaults={
                "title": "A matching opportunity is open",
                "message": f"{opportunity.title} matches your profile. Skill overlap: {match['compatibility_percentage']}%.",
            },
        )
