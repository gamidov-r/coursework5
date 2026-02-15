from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework import status
from rest_framework.test import APIClient, APITestCase

User = get_user_model()


class UserAPITest(APITestCase):
    """Тесты API для пользователей"""

    def setUp(self):
        self.client = APIClient()

    def test_user_registration(self):
        """Тест регистрации пользователя"""
        data = {
            "email": "newuser@example.com",
            "password": "TestPass123!",
            "password2": "TestPass123!",
            "first_name": "Иван",
            "last_name": "Иванов",
        }
        response = self.client.post("/api/users/register/", data, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(User.objects.count(), 1)

    def test_user_login(self):
        """Тест авторизации пользователя"""
        # Создаем пользователя
        user = User.objects.create_user(email="test@example.com", password="testpass123")

        # Пытаемся получить токен
        data = {"email": "test@example.com", "password": "testpass123"}
        response = self.client.post("/api/users/login/", data, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("access", response.data)
        self.assertIn("refresh", response.data)

    def test_user_profile(self):
        """Тест получения профиля"""
        user = User.objects.create_user(email="test@example.com", password="testpass123")
        self.client.force_authenticate(user=user)

        response = self.client.get("/api/users/profile/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["email"], "test@example.com")
