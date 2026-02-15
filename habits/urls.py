from django.urls import path

from . import views

app_name = "habits"

urlpatterns = [
    # Привычки пользователя
    path("", views.HabitListView.as_view(), name="habit_list"),
    path("<int:pk>/", views.HabitDetailView.as_view(), name="habit_detail"),
    # Публичные привычки
    path("public/", views.PublicHabitListView.as_view(), name="public_habits"),
    # Приятные привычки
    path("pleasant/", views.PleasantHabitListView.as_view(), name="pleasant_habits"),
]
