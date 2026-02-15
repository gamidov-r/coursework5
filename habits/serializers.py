from rest_framework import serializers

from .models import Habit


class HabitSerializer(serializers.ModelSerializer):
    """Сериализатор для привычек"""

    class Meta:
        model = Habit
        fields = "__all__"
        read_only_fields = ("user", "created_at", "updated_at")

    def validate(self, data):
        """Дополнительная валидация"""
        # Проверка, что пользователь не указывает свою привычку как связанную
        if data.get("linked_habit"):
            if data["linked_habit"].user != self.context["request"].user:
                raise serializers.ValidationError("Нельзя использовать чужую привычку как связанную")

        # Проверка на периодичность (не чаще 1 раза в 7 дней)
        if data.get("periodicity", 1) > 7:
            raise serializers.ValidationError("Периодичность не может быть реже 1 раза в 7 дней")

        return data

    def create(self, validated_data):
        validated_data["user"] = self.context["request"].user
        return super().create(validated_data)


class HabitPublicSerializer(serializers.ModelSerializer):
    """Сериализатор для публичных привычек (только для чтения)"""

    user_email = serializers.ReadOnlyField(source="user.email")

    class Meta:
        model = Habit
        fields = ("id", "place", "time", "action", "is_pleasant", "periodicity", "duration", "user_email")
        read_only_fields = fields
