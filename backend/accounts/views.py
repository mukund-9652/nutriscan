from django.contrib.auth import authenticate, login, logout
from rest_framework import status, generics
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from .models import UserProfile, Allergy, DietaryRestriction
from .serializers import (
    RegisterSerializer, UserProfileSerializer,
    AllergySerializer, DietaryRestrictionSerializer
)


@api_view(['POST'])
@permission_classes([AllowAny])
def register_view(request):
    serializer = RegisterSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    user = serializer.save()
    login(request, user)
    return Response({'message': 'Registered successfully', 'username': user.username}, status=status.HTTP_201_CREATED)


@api_view(['POST'])
@permission_classes([AllowAny])
def login_view(request):
    username = request.data.get('username')
    password = request.data.get('password')
    user = authenticate(request, username=username, password=password)
    if user:
        login(request, user)
        return Response({'message': 'Login successful', 'username': user.username})
    return Response({'error': 'Invalid credentials'}, status=status.HTTP_401_UNAUTHORIZED)


@api_view(['POST'])
def logout_view(request):
    logout(request)
    return Response({'message': 'Logged out'})


@api_view(['GET'])
def me_view(request):
    return Response({'username': request.user.username, 'email': request.user.email})


@api_view(['GET', 'PUT'])
def profile_view(request):
    profile, _ = UserProfile.objects.get_or_create(user=request.user)
    if request.method == 'GET':
        return Response(UserProfileSerializer(profile).data)
    serializer = UserProfileSerializer(profile, data=request.data, partial=True)
    serializer.is_valid(raise_exception=True)
    serializer.save()
    return Response(serializer.data)


class AllergyListCreate(generics.ListCreateAPIView):
    serializer_class = AllergySerializer

    def get_queryset(self):
        return Allergy.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class AllergyDelete(generics.DestroyAPIView):
    serializer_class = AllergySerializer

    def get_queryset(self):
        return Allergy.objects.filter(user=self.request.user)


class RestrictionListCreate(generics.ListCreateAPIView):
    serializer_class = DietaryRestrictionSerializer

    def get_queryset(self):
        return DietaryRestriction.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class RestrictionDelete(generics.DestroyAPIView):
    serializer_class = DietaryRestrictionSerializer

    def get_queryset(self):
        return DietaryRestriction.objects.filter(user=self.request.user)
