from rest_framework.permissions import BasePermission
from organizations.models import UniversityRepresentative
from .models import User


def university_for_user(user):
    if not user or not user.is_authenticated or user.role != User.Role.UNIVERSITY_REPRESENTATIVE:
        return None
    try:
        return user.university_representative.university
    except UniversityRepresentative.DoesNotExist:
        return None


def has_verified_university_affiliation(user):
    university = university_for_user(user)
    if university is None or not university.verified:
        return False
    try:
        return user.university_representative.status == "VERIFIED"
    except UniversityRepresentative.DoesNotExist:
        return False


class IsRole(BasePermission):
    allowed_roles = ()

    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.role in self.allowed_roles)


class IsStudent(IsRole):
    allowed_roles = (User.Role.STUDENT,)


class IsCompany(IsRole):
    allowed_roles = (User.Role.COMPANY,)


class IsUniversityRepresentative(IsRole):
    allowed_roles = (User.Role.UNIVERSITY_REPRESENTATIVE,)

    def has_permission(self, request, view):
        return super().has_permission(request, view) and university_for_user(request.user) is not None


class IsVerifiedUniversityRepresentative(IsUniversityRepresentative):
    message = "A verified representative of a verified university is required."

    def has_permission(self, request, view):
        return super().has_permission(request, view) and has_verified_university_affiliation(request.user)
