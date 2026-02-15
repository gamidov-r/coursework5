import logging

import requests
from django.conf import settings

logger = logging.getLogger(__name__)

TELEGRAM_API_URL = f"https://api.telegram.org/bot{settings.TELEGRAM_BOT_TOKEN}"


def set_webhook():
    """Установка вебхука для бота"""
    webhook_url = settings.TELEGRAM_WEBHOOK_URL
    url = f"{TELEGRAM_API_URL}/setWebhook"

    try:
        response = requests.post(url, json={"url": webhook_url})
        if response.status_code == 200:
            logger.info(f"Webhook установлен: {webhook_url}")
            return True
        else:
            logger.error(f"Ошибка установки webhook: {response.text}")
            return False
    except Exception as e:
        logger.error(f"Ошибка при установке webhook: {e}")
        return False


def send_telegram_message(chat_id, text):
    """Отправка сообщения через Telegram бота"""
    url = f"{TELEGRAM_API_URL}/sendMessage"

    try:
        response = requests.post(url, json={"chat_id": chat_id, "text": text, "parse_mode": "HTML"})

        if response.status_code == 200:
            return True
        else:
            logger.error(f"Ошибка отправки сообщения: {response.text}")
            return False
    except Exception as e:
        logger.error(f"Ошибка при отправке сообщения: {e}")
        return False


def handle_telegram_update(update):
    """Обработка обновлений от Telegram"""
    try:
        message = update.get("message")
        if not message:
            return

        chat_id = message["chat"]["id"]
        text = message.get("text", "")
        username = message["from"].get("username")

        if text == "/start":
            response = (
                "Привет! Я бот для напоминания о полезных привычках.\n\n"
                "Чтобы начать получать уведомления, тебе нужно:\n"
                "1. Зарегистрироваться в нашем приложении\n"
                "2. В профиле указать свой Telegram username или chat_id\n"
                f"Твой chat_id: {chat_id}\n"
                f"Твой username: @{username if username else 'не указан'}"
            )
            send_telegram_message(chat_id, response)

        elif text == "/help":
            response = (
                "Доступные команды:\n"
                "/start - начать работу с ботом\n"
                "/help - показать это сообщение\n"
                "/habits - мои привычки на сегодня"
            )
            send_telegram_message(chat_id, response)

        else:
            response = "Извини, я понимаю только команды /start и /help"
            send_telegram_message(chat_id, response)

    except Exception as e:
        logger.error(f"Ошибка обработки обновления: {e}")
