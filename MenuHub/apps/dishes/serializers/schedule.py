from rest_framework import serializers

from ..models import DishSchedule


class DishScheduleResponse(serializers.ModelSerializer):
    class Meta:
        model = DishSchedule
        fields = ['weekday', 'mode', 'starts_at', 'ends_at']


class DishScheduleItemRequest(serializers.ModelSerializer):
    class Meta:
        model = DishSchedule
        fields = ['weekday', 'mode', 'starts_at', 'ends_at']

    def validate(self, attrs):
        mode = attrs.get('mode')
        starts_at = attrs.get('starts_at')
        ends_at = attrs.get('ends_at')

        if mode == DishSchedule.Mode.SCHEDULED:
            if not starts_at or not ends_at:
                raise serializers.ValidationError(
                    'Укажите время начала и окончания доступности.'
                )
            # ends_at < starts_at — окно через полночь (22:00–02:00).
            if ends_at == starts_at:
                raise serializers.ValidationError(
                    'Время начала и окончания не должно совпадать.'
                )
        elif starts_at or ends_at:
            raise serializers.ValidationError(
                'Время указывается только для режима "по расписанию".'
            )
        return attrs


class DishScheduleBulkUpdateRequest(serializers.Serializer):
    items = DishScheduleItemRequest(many=True)

    def validate_items(self, items):
        weekdays = [item['weekday'] for item in items]
        if len(weekdays) != len(set(weekdays)):
            raise serializers.ValidationError('Дни недели не должны повторяться.')
        return items
