from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters, generics, permissions

from .models import Habit
from .paginations import HabitPagination
from .permissions import IsOwnerOrReadOnly
from .serializers import HabitPublicSerializer, HabitSerializer


class HabitListView(generics.ListCreateAPIView):
    """Список привычек текущего пользователя и создание новых"""

    serializer_class = HabitSerializer
    permission_classes = [permissions.IsAuthenticated, IsOwnerOrReadOnly]
    pagination_class = HabitPagination
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ["is_pleasant", "is_public", "periodicity"]
    ordering_fields = ["time", "created_at"]
    ordering = ["time"]

    def get_queryset(self):
        return Habit.objects.filter(user=self.request.user)


class HabitDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Детальный просмотр, редактирование и удаление привычки"""

    serializer_class = HabitSerializer
    permission_classes = [permissions.IsAuthenticated, IsOwnerOrReadOnly]

    def get_queryset(self):
        return Habit.objects.filter(user=self.request.user)


class PublicHabitListView(generics.ListAPIView):
    """Список публичных привычек (только для чтения)"""

    serializer_class = HabitPublicSerializer
    permission_classes = [permissions.AllowAny]
    pagination_class = HabitPagination
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ["is_pleasant", "periodicity"]
    ordering_fields = ["time", "created_at"]
    ordering = ["-created_at"]

    def get_queryset(self):
        return Habit.objects.filter(is_public=True)


class PleasantHabitListView(generics.ListAPIView):
    """Список приятных привычек текущего пользователя"""

    serializer_class = HabitSerializer
    permission_classes = [permissions.IsAuthenticated]
    pagination_class = HabitPagination

    def get_queryset(self):
        return Habit.objects.filter(user=self.request.user, is_pleasant=True)
