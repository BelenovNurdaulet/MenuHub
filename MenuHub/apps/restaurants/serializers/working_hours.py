from rest_framework import serializers

from ..models import RestaurantWorkingHours


class WorkingHoursResponse(serializers.ModelSerializer):
    class Meta:
        model = RestaurantWorkingHours
        fields = ['weekday', 'is_closed', 'opens_at', 'closes_at', 'break_starts_at', 'break_ends_at']


def _break_within_hours(opens_at, closes_at, break_starts_at, break_ends_at) -> bool:
    """Сравнивает в минутах от открытия, поэтому работает и для графика через полночь."""
    def since_opening(value):
        return ((value.hour - opens_at.hour) * 60 + value.minute - opens_at.minute) % (24 * 60)

    return since_opening(break_starts_at) < since_opening(break_ends_at) <= since_opening(closes_at)


class WorkingHoursItemRequest(serializers.ModelSerializer):
    class Meta:
        model = RestaurantWorkingHours
        fields = ['weekday', 'is_closed', 'opens_at', 'closes_at', 'break_starts_at', 'break_ends_at']

    def validate(self, attrs):
        is_closed = attrs.get('is_closed', False)
        opens_at = attrs.get('opens_at')
        closes_at = attrs.get('closes_at')
        if not is_closed and (opens_at is None or closes_at is None):
            raise serializers.ValidationError('Укажите часы работы или отметьте день как выходной.')
        # closes_at < opens_at — ночной график (18:00–02:00): закрытие на следующие сутки.
        if opens_at and closes_at and closes_at == opens_at:
            raise serializers.ValidationError('Время открытия и закрытия не должно совпадать.')

        break_starts_at = attrs.get('break_starts_at')
        break_ends_at = attrs.get('break_ends_at')
        if bool(break_starts_at) != bool(break_ends_at):
            raise serializers.ValidationError('Укажите оба времени перерыва.')
        if break_starts_at and break_ends_at:
            if break_ends_at == break_starts_at:
                raise serializers.ValidationError('Начало и окончание перерыва не должны совпадать.')
            if not is_closed and not _break_within_hours(opens_at, closes_at, break_starts_at, break_ends_at):
                raise serializers.ValidationError('Перерыв должен быть внутри часов работы.')
        return attrs


class WorkingHoursBulkUpdateRequest(serializers.Serializer):
    items = WorkingHoursItemRequest(many=True)

    def validate_items(self, items):
        weekdays = [item['weekday'] for item in items]
        if len(weekdays) != len(set(weekdays)):
            raise serializers.ValidationError('Дни недели не должны повторяться.')
        return items
