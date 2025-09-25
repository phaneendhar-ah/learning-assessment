from rest_framework import generics, permissions, status
from rest_framework.authtoken.models import Token
from rest_framework.response import Response
from rest_framework.views import APIView
from django.contrib.auth import authenticate
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from rest_framework_simplejwt.tokens import RefreshToken
from .models import User, State, City, Country
from .serializers import UserSerializer, UserCreateSerializer, StateSerializer, CitySerializer, CountrySerializer
from .pagination import UserCursorPagination


class UserListCreateView(generics.ListCreateAPIView):
    queryset = User.objects.all().order_by("-created_at")
    pagination_class = UserCursorPagination

    def get_permissions(self):
        if self.request.method == "POST":
            return [permissions.AllowAny()]
        return [permissions.IsAuthenticated()]

    def get_serializer_class(self):
        if self.request.method == "POST":
            return UserCreateSerializer
        return UserSerializer


class UserRetrieveUpdateDestroyView(generics.RetrieveUpdateDestroyAPIView):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated]


class SignInView(TokenObtainPairView):
    """
    POST { "username": "user", "password": "pass" }
    Response: { "refresh": "...", "access": "..." }
    """
    permission_classes = [permissions.AllowAny]


class RefreshTokenView(TokenRefreshView):
    permission_classes = [permissions.AllowAny]


class SignOutView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        try:
            refresh_token = request.data["refresh"]
            token = RefreshToken(refresh_token)
            token.blacklist()
            return Response({"message": "Signed out successfully"}, status=status.HTTP_200_OK)
        except Exception:
            return Response({"error": "Invalid refresh token"}, status=status.HTTP_400_BAD_REQUEST)


class SignUpView(generics.CreateAPIView):
    queryset = User.objects.all()
    serializer_class = UserCreateSerializer
    permission_classes = [permissions.AllowAny]

    def perform_create(self, serializer):
        self.user = serializer.save()

    def create(self, request, *args, **kwargs):
        response = super().create(request, *args, **kwargs)
        refresh = RefreshToken.for_user(self.user)
        response.data["refresh"] = str(refresh)
        response.data["access"] = str(refresh.access_token)
        return response

class CountryListCreateView(generics.ListCreateAPIView):
    """
    List and create countries.
    - Only authenticated users can access
    - Each user only sees their own countries
    """
    serializer_class = CountrySerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Country.objects.filter(my_user=self.request.user)


class CountryRetrieveUpdateDestroyView(generics.RetrieveUpdateDestroyAPIView):
    """
    Retrieve, update, or delete a country by ID.
    - Restricted to the owner
    """
    serializer_class = CountrySerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Country.objects.filter(my_user=self.request.user)


class StateListCreateView(generics.ListCreateAPIView):
    """
    List and create states.
    - Each state is tied to the authenticated user
    """
    serializer_class = StateSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return State.objects.filter(my_user=self.request.user)


class StateRetrieveUpdateDestroyView(generics.RetrieveUpdateDestroyAPIView):
    """
    Retrieve, update, or delete a state by ID.
    - Restricted to the owner
    """
    serializer_class = StateSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return State.objects.filter(my_user=self.request.user)


class CityListCreateView(generics.ListCreateAPIView):
    """
    List and create cities.
    - Each city is tied to the authenticated user
    """
    serializer_class = CitySerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return City.objects.filter(my_user=self.request.user)


class CityRetrieveUpdateDestroyView(generics.RetrieveUpdateDestroyAPIView):
    """
    Retrieve, update, or delete a city by ID.
    - Restricted to the owner
    """
    serializer_class = CitySerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return City.objects.filter(my_user=self.request.user)
