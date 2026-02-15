import json
import logging

from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

from .bot import handle_telegram_update

logger = logging.getLogger(__name__)


@csrf_exempt
@require_POST
def telegram_webhook(request):
    """
    получение обновлений от Telegram
    """
    try:
        update = json.loads(request.body)
        logger.info(f"Получено обновление от Telegram: {update}")

        # Обрабатываем обновление в фоне
        handle_telegram_update(update)

        return JsonResponse({"status": "ok"})
    except Exception as e:
        logger.error(f"Ошибка обработки webhook: {e}")
        return JsonResponse({"status": "error"}, status=500)
