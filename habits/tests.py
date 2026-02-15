from datetime import time, timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APIClient, APITestCase

from .models import Habit

User = get_user_model()


class HabitModelTest(TestCase):
    """Тесты модели Habit"""

    def setUp(self):
        self.user = User.objects.create_user(email="test@example.com", password="testpass123")

    def test_create_habit(self):
        """Тест создания привычки"""
        habit = Habit.objects.create(
            user=self.user,
            place="Дом",
            time=time(10, 0),
            action="Выпить стакан воды",
            is_pleasant=False,
            periodicity=1,
            reward="Шоколадка",
            duration=timedelta(minutes=1),
        )

        self.assertEqual(habit.place, "Дом")
        self.assertEqual(habit.action, "Выпить стакан воды")
        self.assertEqual(habit.user, self.user)
        self.assertFalse(habit.is_pleasant)
        self.assertEqual(habit.periodicity, 1)

    def test_habit_validation(self):
        """Тест валидации привычки"""
        # Создаем приятную привычку
        pleasant = Habit.objects.create(
            user=self.user,
            place="Дом",
            time=time(10, 0),
            action="Послушать музыку",
            is_pleasant=True,
            periodicity=1,
            duration=timedelta(minutes=5),
        )

        # Пытаемся создать полезную привычку с вознаграждением и связанной привычкой
        with self.assertRaises(Exception):
            Habit.objects.create(
                user=self.user,
                place="Дом",
                time=time(10, 0),
                action="Сделать зарядку",
                is_pleasant=False,
                periodicity=1,
                linked_habit=pleasant,
                reward="Шоколадка",
                duration=timedelta(minutes=10),
            )


class HabitAPITest(APITestCase):
    """Тесты API для привычек"""

    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(email="test@example.com", password="testpass123")
        self.client.force_authenticate(user=self.user)

        # Создаем тестовые привычки
        self.habit1 = Habit.objects.create(
            user=self.user,
            place="Дом",
            time=time(10, 0),
            action="Зарядка",
            is_pleasant=False,
            periodicity=1,
            reward="Кофе",
            duration=timedelta(minutes=10),
        )

        self.habit2 = Habit.objects.create(
            user=self.user,
            place="Офис",
            time=time(15, 0),
            action="Прогулка",
            is_pleasant=True,
            periodicity=2,
            duration=timedelta(minutes=15),
        )

    def test_get_habits_list(self):
        """Тест получения списка привычек"""
        response = self.client.get("/api/habits/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data["results"]), 2)

    def test_create_habit(self):
        """Тест создания привычки через API"""
        data = {
            "place": "Спортзал",
            "time": "18:00:00",
            "action": "Тренировка",
            "is_pleasant": False,
            "periodicity": 3,
            "reward": "Протеин",
            "duration": "00:45:00",
        }
        response = self.client.post("/api/habits/", data, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Habit.objects.count(), 3)

    def test_get_public_habits(self):
        """Тест получения публичных привычек"""
        # Делаем одну привычку публичной
        self.habit1.is_public = True
        self.habit1.save()

        response = self.client.get("/api/habits/public/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data["results"]), 1)

    def test_update_own_habit(self):
        """Тест обновления своей привычки"""
        data = {"action": "Обновленная зарядка"}
        response = self.client.patch(f"/api/habits/{self.habit1.id}/", data, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.habit1.refresh_from_db()
        self.assertEqual(self.habit1.action, "Обновленная зарядка")

    def test_delete_own_habit(self):
        """Тест удаления своей привычки"""
        response = self.client.delete(f"/api/habits/{self.habit1.id}/")
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Habit.objects.count(), 1)

    def test_cannot_update_others_habit(self):
        """Тест невозможности обновить чужую привычку"""
        other_user = User.objects.create_user(email="other@example.com", password="testpass123")
        other_habit = Habit.objects.create(
            user=other_user,
            place="Дом",
            time=time(10, 0),
            action="Чужая привычка",
            is_pleasant=False,
            periodicity=1,
            duration=timedelta(minutes=5),
        )

        response = self.client.get(f"/api/habits/{other_habit.id}/")
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
