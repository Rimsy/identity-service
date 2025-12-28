from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from django.contrib.auth import authenticate
from rest_framework_simplejwt.tokens import RefreshToken
from django.db import IntegrityError
from identity.models import User
from rest_framework_simplejwt.exceptions import TokenError


@api_view(['POST'])
def register_view(request):
    email = request.data.get('email')
    password = request.data.get('password')

    # ✅ Correct validation message
    if not email or not password:
        return Response(
            {"error": "Email and password are required"},
            status=status.HTTP_400_BAD_REQUEST
        )

    if User.objects.filter(email=email).exists():
        return Response(
            {"error": "Email already exists"},
            status=status.HTTP_400_BAD_REQUEST
        )

    try:
        # ✅ DO NOT hash password here
        user = User.objects.create_user(
            email=email,
            password=password,      # <-- raw password
            role=User.PATIENT       # <-- enforced default
        )
    except IntegrityError:
        return Response(
            {"error": "Email already registered"},
            status=status.HTTP_400_BAD_REQUEST
        )

    return Response(
        {
            "message": "User registered successfully",
            "user": {
                "id": str(user.id),
                "email": user.email,
                "role": user.role
            }
        },
        status=status.HTTP_201_CREATED
    )


@api_view(['POST'])
def login_view(request):
    email = request.data.get('email')
    password = request.data.get('password')

    if not email or not password:
        return Response(
            {"error": "Email and password are required"},
            status=status.HTTP_400_BAD_REQUEST
        )

    user = authenticate(request, email=email, password=password)

    if not user:
        return Response(
            {"error": "Invalid credentials"},
            status=status.HTTP_401_UNAUTHORIZED
        )

    refresh = RefreshToken.for_user(user)

    return Response({
        "message": "Login successful",
        "access_token": str(refresh.access_token),
        "refresh_token": str(refresh),
        "token_type": "Bearer",
        "expires_in": 3600,
        "user": {
            "id": str(user.id),
            "email": user.email,
            "role": user.role,
            "is_staff": user.is_staff
        }
    })

@api_view(['POST'])
def refresh_token_view(request):
    refresh_token = request.data.get("refresh_token")

    if not refresh_token:
        return Response(
            {"error": "refresh_token is required"},
            status=status.HTTP_400_BAD_REQUEST
        )

    try:
        refresh = RefreshToken(refresh_token)
        access_token = refresh.access_token

        return Response({
            "access_token": str(access_token),
            "token_type": "Bearer",
            "expires_in": 3600  # must match ACCESS_TOKEN_LIFETIME
        }, status=status.HTTP_200_OK)

    except TokenError:
        return Response(
            {"error": "Invalid or expired refresh token"},
            status=status.HTTP_401_UNAUTHORIZED
        )
