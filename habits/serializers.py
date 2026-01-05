from rest_framework import serializers

from .models import Habit


class HabitSerializer(serializers.ModelSerializer):
    class Meta:
        model = Habit
        fields = [
            "id",
            "place",
            "time",
            "action",
            "is_pleasant",
            "related_habit",
            "periodicity",
            "reward",
            "execution_time",
            "is_public",
            "user",  # будет read-only
            "next_reminder",
        ]
        read_only_fields = ["user", "next_reminder"]

    def create(self, validated_data):
        # Автоматически привязываем привычку к текущему пользователю
        validated_data["user"] = self.context["request"].user
        return super().create(validated_data)
