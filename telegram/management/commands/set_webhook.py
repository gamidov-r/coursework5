from django.core.management.base import BaseCommand

from telegram.bot import set_webhook


class Command(BaseCommand):
    help = "Установка вебхука для Telegram бота"

    def handle(self, *args, **options):
        if set_webhook():
            self.stdout.write(self.style.SUCCESS("Webhook успешно установлен"))
        else:
            self.stdout.write(self.style.ERROR("Ошибка установки webhook"))
