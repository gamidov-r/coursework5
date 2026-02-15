from django.contrib.auth import get_user_model
from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework_simplejwt.views import TokenObtainPairView

from .serializers import UserCreateSerializer, UserSerializer, UserTelegramSerializer

User = get_user_model()


class UserRegistrationView(generics.CreateAPIView):
    """Регистрация пользователя"""

    queryset = User.objects.all()
    serializer_class = UserCreateSerializer
    permission_classes = [permissions.AllowAny]


class UserProfileView(generics.RetrieveUpdateAPIView):
    """Просмотр и редактирование профиля"""

    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        return self.request.user


class UserTelegramView(generics.UpdateAPIView):
    """Обновление Telegram данных пользователя"""

    serializer_class = UserTelegramSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        return self.request.user
