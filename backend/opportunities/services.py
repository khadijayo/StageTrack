from django.utils import timezone


def check_eligibility(student, opportunity):
    reasons = []
    if opportunity.status != opportunity.Status.PUBLISHED:
        reasons.append("This opportunity is not published.")
    if opportunity.application_deadline < timezone.now():
        reasons.append("The application deadline has passed.")

    degrees = opportunity.degree_requirements.all()
    if degrees.exists() and (not student.degree_level_id or not degrees.filter(pk=student.degree_level_id).exists()):
        reasons.append("Your degree level does not meet this opportunity's requirements.")
    specialties = opportunity.specialty_requirements.all()
    if specialties.exists() and (not student.specialty_id or not specialties.filter(pk=student.specialty_id).exists()):
        reasons.append("Your specialty does not meet this opportunity's requirements.")
    universities = opportunity.eligible_universities.all()
    if universities.exists() and (not student.university_id or not universities.filter(pk=student.university_id).exists()):
        reasons.append("Your university is not included in the eligible universities.")
    countries = opportunity.eligible_countries.all()
    if countries.exists() and (not student.country_id or not countries.filter(pk=student.country_id).exists()):
        reasons.append("Your country is not included in the eligible countries.")

    if opportunity.applicant_scope == opportunity.ApplicantScope.LOCAL:
        if not student.country_id or student.country_id != opportunity.country_id:
            reasons.append("This opportunity is limited to applicants in its country.")
    elif opportunity.applicant_scope == opportunity.ApplicantScope.INTERNATIONAL:
        if not student.country_id:
            reasons.append("Add your country to check whether you qualify as an international applicant.")
        elif student.country_id == opportunity.country_id:
            reasons.append("This opportunity is limited to international applicants.")

    return {"eligible": not reasons, "reasons": reasons}


def calculate_skill_match(student, opportunity):
    required = list(opportunity.required_skills.all())
    student_ids = set(student.skills.values_list("id", flat=True))
    matched = [skill for skill in required if skill.id in student_ids]
    missing = [skill for skill in required if skill.id not in student_ids]
    percent = round(len(matched) * 100 / len(required)) if required else 100
    return {
        "compatibility_percentage": percent,
        "matched_skills": [{"id": skill.id, "name": skill.name} for skill in matched],
        "missing_skills": [{"id": skill.id, "name": skill.name} for skill in missing],
    }
