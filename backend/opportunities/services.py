from django.utils import timezone


def check_eligibility(student, opportunity):
    """Return application availability; profile requirements are guidance only."""
    reasons = []
    if opportunity.status != opportunity.Status.PUBLISHED:
        reasons.append("This opportunity is not published.")
    if opportunity.application_deadline < timezone.now():
        reasons.append("The application deadline has passed.")
    return {"eligible": not reasons, "reasons": reasons}


def calculate_skill_match(student, opportunity):
    required = list(opportunity.required_skills.all())
    student_ids = set(student.skills.values_list("id", flat=True)) if student and student.pk else set()
    matched = [skill for skill in required if skill.id in student_ids]
    missing = [skill for skill in required if skill.id not in student_ids]
    percent = round(len(matched) * 100 / len(required)) if required else 100
    return {
        "compatibility_percentage": percent,
        "matched_skills": [{"id": skill.id, "name": skill.name} for skill in matched],
        "missing_skills": [{"id": skill.id, "name": skill.name} for skill in missing],
    }
