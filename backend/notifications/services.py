from opportunities.services import calculate_skill_match, check_eligibility
from profiles.models import StudentProfile
from .models import Notification


def notify_university_students(university, *, category, title, message, target_url, dedupe_key):
    """Create one durable, deduplicated in-app event for each affiliated student."""
    from profiles.models import StudentProfile

    user_ids = StudentProfile.objects.filter(university=university).values_list("user_id", flat=True)
    Notification.objects.bulk_create(
        [
            Notification(
                user_id=user_id,
                category=category,
                title=title,
                message=message,
                target_url=target_url,
                dedupe_key=f"{dedupe_key}:user:{user_id}",
            )
            for user_id in user_ids
        ],
        ignore_conflicts=True,
    )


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
            dedupe_key=f"opportunity-match:{opportunity.pk}:user:{student.user_id}",
            defaults={
                "title": "A matching opportunity is open",
                "message": f"{opportunity.title} matches your profile. Skill overlap: {match['compatibility_percentage']}%.",
                "category": "MATCH",
                "target_url": f"/opportunities/{opportunity.pk}/",
            },
        )
