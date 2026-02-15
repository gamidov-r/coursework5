from datetime import timedelta

from django.core.exceptions import ValidationError


def validate_habit(habit):
    """Валидатор для модели привычки"""

    # 1. Исключить одновременный выбор связанной привычки и указания вознаграждения
    if habit.linked_habit and habit.reward:
        raise ValidationError("Нельзя одновременно указывать связанную привычку и вознаграждение")

    # 2. Время выполнения должно быть не больше 120 секунд
    max_duration = timedelta(seconds=120)
    if habit.duration > max_duration:
        raise ValidationError("Время выполнения не должно превышать 120 секунд")

    # 3. В связанные привычки могут попадать только привычки с признаком приятной привычки
    if habit.linked_habit and not habit.linked_habit.is_pleasant:
        raise ValidationError("Связанная привычка должна быть приятной")

    # 4. У приятной привычки не может быть вознаграждения или связанной привычки
    if habit.is_pleasant:
        if habit.reward:
            raise ValidationError("У приятной привычки не может быть вознаграждения")
        if habit.linked_habit:
            raise ValidationError("У приятной привычки не может быть связанной привычки")

    # 5. Периодичность проверяется через choices и валидаторы в модели
    # Это уже настроено в модели через choices и MaxValueValidator

    return True
