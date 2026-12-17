from rest_framework import generics, permissions
from rest_framework.response import Response
from rest_framework.views import APIView
from .models import User
from .serializers import (
    CompanyRegistrationSerializer, CurrentUserSerializer,
    StudentRegistrationSerializer, UniversityRegistrationSerializer,
)


class StudentRegistrationView(generics.CreateAPIView):
    permission_classes = (permissions.AllowAny,)
    serializer_class = StudentRegistrationSerializer


class CompanyRegistrationView(generics.CreateAPIView):
    permission_classes = (permissions.AllowAny,)
    serializer_class = CompanyRegistrationSerializer


class UniversityRegistrationView(generics.CreateAPIView):
    permission_classes = (permissions.AllowAny,)
    serializer_class = UniversityRegistrationSerializer


class CurrentUserView(APIView):
    permission_classes = (permissions.IsAuthenticated,)
    serializer_class = CurrentUserSerializer

    def get(self, request):
        return Response(CurrentUserSerializer(request.user).data)
