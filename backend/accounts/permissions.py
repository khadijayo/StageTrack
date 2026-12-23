from rest_framework.permissions import BasePermission
from organizations.models import UniversityProfile, UniversityRepresentative
from .models import User


def university_for_user(user):
    if not user or not user.is_authenticated or user.role != User.Role.UNIVERSITY:
        return None
    try:
        return user.university_representative.university
    except UniversityRepresentative.DoesNotExist:
        try:
            return user.university_profile
        except UniversityProfile.DoesNotExist:
            return None


def has_verified_university_affiliation(user):
    university = university_for_user(user)
    if university is None or not university.verified:
        return False
    try:
        return user.university_representative.status == "VERIFIED"
    except UniversityRepresentative.DoesNotExist:
        # Compatibility for profile owners created before representative records
        # were introduced; the data migration creates their explicit records.
        return university.user_id == user.pk


class IsRole(BasePermission):
    allowed_roles = ()

    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.role in self.allowed_roles)


class IsStudent(IsRole):
    allowed_roles = (User.Role.STUDENT,)


class IsCompany(IsRole):
    allowed_roles = (User.Role.COMPANY,)


class IsUniversity(IsRole):
    allowed_roles = (User.Role.UNIVERSITY,)

    def has_permission(self, request, view):
        return super().has_permission(request, view) and university_for_user(request.user) is not None


class IsVerifiedUniversityRepresentative(IsUniversity):
    message = "A verified representative of a verified university is required."

    def has_permission(self, request, view):
        return super().has_permission(request, view) and has_verified_university_affiliation(request.user)
