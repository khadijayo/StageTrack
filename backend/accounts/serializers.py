from django.contrib.auth.password_validation import validate_password
from django.db import transaction
from rest_framework import serializers
from .models import User
from organizations.models import CompanyProfile, UniversityProfile, UniversityRepresentative
from profiles.models import StudentProfile
from taxonomy.models import Country, DegreeLevel, Specialty


class CurrentUserSerializer(serializers.ModelSerializer):
    university_id = serializers.SerializerMethodField()
    university_name = serializers.SerializerMethodField()
    university_representative_status = serializers.SerializerMethodField()
    university_verified = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = ("id", "email", "email_verified", "is_demo_account", "first_name", "last_name", "role", "university_id", "university_name", "university_verified", "university_representative_status")
        read_only_fields = fields

    def get_university_id(self, obj) -> int | None:
        university = self._university(obj)
        return university.pk if university else None

    def get_university_name(self, obj) -> str | None:
        university = self._university(obj)
        return university.name if university else None

    def get_university_verified(self, obj) -> bool | None:
        university = self._university(obj)
        return university.verified if university else None

    def get_university_representative_status(self, obj) -> str | None:
        try:
            return obj.university_representative.status
        except UniversityRepresentative.DoesNotExist:
            return UniversityRepresentative.Status.VERIFIED if hasattr(obj, "university_profile") and obj.university_profile.verified else None

    @staticmethod
    def _university(obj):
        try:
            return obj.university_representative.university
        except UniversityRepresentative.DoesNotExist:
            return getattr(obj, "university_profile", None)


class PasswordChangeSerializer(serializers.Serializer):
    current_password = serializers.CharField(write_only=True)
    new_password = serializers.CharField(write_only=True, validators=[validate_password])

    def validate_current_password(self, value):
        if not self.context["request"].user.check_password(value):
            raise serializers.ValidationError("Current password is incorrect.")
        return value

    def validate_new_password(self, value):
        validate_password(value, self.context["request"].user)
        return value


class RegistrationSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True, min_length=8, validators=[validate_password])
    first_name = serializers.CharField(max_length=150)
    last_name = serializers.CharField(max_length=150, required=False, allow_blank=True)

    def validate_email(self, value):
        normalized = value.strip().lower()
        if User.objects.filter(email__iexact=normalized).exists():
            raise serializers.ValidationError("An account with this email already exists.")
        return normalized

    def create_user(self, role, validated_data):
        return User.objects.create_user(role=role, email_verified=True, **validated_data)

    def to_representation(self, instance):
        return CurrentUserSerializer(instance).data


class StudentRegistrationSerializer(RegistrationSerializer):
    country = serializers.PrimaryKeyRelatedField(queryset=Country.objects.all(), required=False, allow_null=True)
    country_name = serializers.CharField(max_length=120, required=False, allow_blank=True)
    city = serializers.CharField(max_length=120, required=False, allow_blank=True)
    university = serializers.PrimaryKeyRelatedField(queryset=UniversityProfile.objects.all(), required=False, allow_null=True)
    university_name = serializers.CharField(max_length=200, required=False, allow_blank=True)
    degree_level = serializers.PrimaryKeyRelatedField(queryset=DegreeLevel.objects.all(), required=False, allow_null=True)
    degree_level_name = serializers.CharField(max_length=120, required=False, allow_blank=True)
    specialty = serializers.PrimaryKeyRelatedField(queryset=Specialty.objects.all(), required=False, allow_null=True)
    specialty_name = serializers.CharField(max_length=120, required=False, allow_blank=True)

    @transaction.atomic
    def create(self, validated_data):
        profile_data = {
            key: validated_data.pop(key)
            for key in ("country", "country_name", "university", "university_name", "degree_level", "degree_level_name", "specialty", "specialty_name")
            if key in validated_data
        }
        for field, model, name_field in (
            ("university", UniversityProfile, "university_name"),
            ("degree_level", DegreeLevel, "degree_level_name"),
            ("specialty", Specialty, "specialty_name"),
        ):
            if not profile_data.get(field) and profile_data.get(name_field):
                profile_data[field] = model.objects.filter(name__iexact=profile_data[name_field].strip()).first()
        city = validated_data.pop("city", "")
        user = self.create_user(User.Role.STUDENT, validated_data)
        StudentProfile.objects.create(user=user, city=city, **profile_data)
        return user


class CompanyRegistrationSerializer(RegistrationSerializer):
    name = serializers.CharField(max_length=200)
    country = serializers.PrimaryKeyRelatedField(queryset=Country.objects.all())
    city = serializers.CharField(max_length=120, required=False, allow_blank=True)
    website = serializers.URLField(required=False, allow_blank=True)
    contact_phone = serializers.CharField(max_length=32, required=False, allow_blank=True)

    @transaction.atomic
    def create(self, validated_data):
        profile_data = {"country": validated_data.pop("country"), "city": validated_data.pop("city", ""), "website": validated_data.pop("website", ""), "contact_phone": validated_data.pop("contact_phone", "")}
        name = validated_data.pop("name")
        user = self.create_user(User.Role.COMPANY, validated_data)
        CompanyProfile.objects.create(user=user, name=name, **profile_data)
        return user


class UniversityRepresentativeRegistrationSerializer(RegistrationSerializer):
    university = serializers.PrimaryKeyRelatedField(queryset=UniversityProfile.objects.all(), required=False)
    name = serializers.CharField(max_length=200, required=False, allow_blank=True)
    country = serializers.PrimaryKeyRelatedField(queryset=Country.objects.all(), required=False)
    city = serializers.CharField(max_length=120, required=False, allow_blank=True)
    website = serializers.URLField(required=False, allow_blank=True)
    contact_phone = serializers.CharField(max_length=32, required=False, allow_blank=True)

    def validate(self, attrs):
        university = attrs.get("university")
        if university:
            if any(attrs.get(field) for field in ("name", "country", "city", "website", "contact_phone")):
                raise serializers.ValidationError("Choose an existing university or provide details for a new university.")
        elif not attrs.get("name") or not attrs.get("country"):
            raise serializers.ValidationError({"university": "Select an existing university or provide a name and country for a new one."})
        elif UniversityProfile.objects.filter(name__iexact=attrs["name"].strip()).exists():
            raise serializers.ValidationError({"name": "A university with this name already exists. Choose it from the existing universities list."})
        return attrs

    @transaction.atomic
    def create(self, validated_data):
        university = validated_data.pop("university", None)
        new_university_data = None
        if university is None:
            new_university_data = {
                "name": validated_data.pop("name"),
                "country": validated_data.pop("country"),
                "city": validated_data.pop("city", ""),
                "website": validated_data.pop("website", ""),
                "contact_phone": validated_data.pop("contact_phone", ""),
            }
        user = self.create_user(User.Role.UNIVERSITY_REPRESENTATIVE, validated_data)
        if new_university_data is not None:
            university = UniversityProfile.objects.create(user=user, **new_university_data)
        UniversityRepresentative.objects.create(user=user, university=university)
        return user
