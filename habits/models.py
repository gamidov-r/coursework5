from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models

from .validators import validate_habit


class Habit(models.Model):
    """Модель привычки"""

    PERIOD_CHOICES = [
        (1, "Ежедневно"),
        (2, "Раз в 2 дня"),
        (3, "Раз в 3 дня"),
        (4, "Раз в 4 дня"),
        (5, "Раз в 5 дней"),
        (6, "Раз в 6 дней"),
        (7, "Раз в неделю"),
    ]

    # Основные поля
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="habits", verbose_name="Пользователь"
    )
    place = models.CharField(max_length=255, verbose_name="Место")
    time = models.TimeField(verbose_name="Время выполнения")
    action = models.CharField(max_length=255, verbose_name="Действие")

    # Признаки
    is_pleasant = models.BooleanField(default=False, verbose_name="Признак приятной привычки")
    is_public = models.BooleanField(default=False, verbose_name="Признак публичности")

    # Связи
    linked_habit = models.ForeignKey(
        "self",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="linked_to",
        verbose_name="Связанная привычка",
        help_text="Привычка, которая связана с другой привычкой",
    )

    # Периодичность
    periodicity = models.PositiveSmallIntegerField(
        choices=PERIOD_CHOICES,
        default=1,
        validators=[MinValueValidator(1), MaxValueValidator(7)],
        verbose_name="Периодичность (в днях)",
    )

    # Вознаграждение
    reward = models.CharField(max_length=255, null=True, blank=True, verbose_name="Вознаграждение")

    # Время на выполнение
    duration = models.DurationField(
        verbose_name="Время на выполнение", help_text="Время, которое предположительно потратит пользователь"
    )

    # Метаданные
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Дата обновления")

    class Meta:
        verbose_name = "Привычка"
        verbose_name_plural = "Привычки"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.action} в {self.time} в {self.place}"

    def clean(self):
        validate_habit(self)

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)
