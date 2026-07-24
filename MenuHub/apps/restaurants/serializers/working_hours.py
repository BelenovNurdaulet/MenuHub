from rest_framework import serializers

from ..models import RestaurantWorkingHours


class WorkingHoursResponse(serializers.ModelSerializer):
    class Meta:
        model = RestaurantWorkingHours
        fields = ['weekday', 'is_closed', 'opens_at', 'closes_at', 'break_starts_at', 'break_ends_at']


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
        if opens_at and closes_at and closes_at <= opens_at:
            raise serializers.ValidationError('Время закрытия должно быть позже времени открытия.')

        break_starts_at = attrs.get('break_starts_at')
        break_ends_at = attrs.get('break_ends_at')
        if bool(break_starts_at) != bool(break_ends_at):
            raise serializers.ValidationError('Укажите оба времени перерыва.')
        if break_starts_at and break_ends_at and break_ends_at <= break_starts_at:
            raise serializers.ValidationError('Окончание перерыва должно быть позже начала.')
        return attrs


class WorkingHoursBulkUpdateRequest(serializers.Serializer):
    items = WorkingHoursItemRequest(many=True)

    def validate_items(self, items):
        weekdays = [item['weekday'] for item in items]
        if len(weekdays) != len(set(weekdays)):
            raise serializers.ValidationError('Дни недели не должны повторяться.')
        return items
