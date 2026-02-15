import logging
from datetime import datetime, timedelta

from celery import shared_task
from django.utils import timezone

from telegram.bot import send_telegram_message

from .models import Habit

logger = logging.getLogger(__name__)


@shared_task
def send_habit_reminders():
    """
    Отправка напоминаний о привычках
    Запускается по расписанию через Celery Beat
    """
    now = timezone.now()
    current_time = now.time()
    current_date = now.date()

    logger.info(f"Запуск отправки напоминаний в {now}")

    # Получаем все привычки, время которых наступило
    habits = Habit.objects.filter(time__hour=current_time.hour, time__minute=current_time.minute).select_related(
        "user"
    )

    sent_count = 0

    for habit in habits:
        # Проверяем периодичность
        if not should_send_reminder(habit, current_date):
            continue

        # Проверяем наличие Telegram chat_id у пользователя
        if not habit.user.telegram_chat_id:
            logger.warning(f"У пользователя {habit.user.email} нет Telegram chat_id")
            continue

        # Формируем сообщение
        message = format_habit_message(habit)

        # Отправляем в Telegram
        success = send_telegram_message(habit.user.telegram_chat_id, message)

        if success:
            sent_count += 1
            logger.info(f"Напоминание отправлено пользователю {habit.user.email}")
        else:
            logger.error(f"Ошибка отправки пользователю {habit.user.email}")

    logger.info(f"Отправлено напоминаний: {sent_count}")
    return f"Sent {sent_count} reminders"


def should_send_reminder(habit, current_date):
    """
    Проверка, нужно ли отправлять напоминание сегодня
    с учетом периодичности
    """
    # Получаем дату создания привычки
    creation_date = habit.created_at.date()

    # Разница в днях
    days_diff = (current_date - creation_date).days

    # Отправляем, если разница дней делится на периодичность без остатка
    return days_diff % habit.periodicity == 0


def format_habit_message(habit):
    """Форматирование сообщения о привычке"""
    message = f"Напоминание о привычке!\n\n"
    message += f"Место: {habit.place}\n"
    message += f"Время: {habit.time.strftime('%H:%M')}\n"
    message += f"Действие: {habit.action}\n"

    if habit.is_pleasant:
        message += f"Это приятная привычка!\n"
    else:
        if habit.reward:
            message += f"Вознаграждение: {habit.reward}\n"
        if habit.linked_habit:
            message += f"После выполнения: {habit.linked_habit.action}\n"

    message += f"\nВремя выполнения: {habit.duration.seconds // 60} мин."

    return message
