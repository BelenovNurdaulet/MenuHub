from rest_framework import serializers

from ..models import TableGroup


class TableGroupShortResponse(serializers.ModelSerializer):
    class Meta:
        model = TableGroup
        fields = ['id', 'name']


class TableGroupListResponse(serializers.ModelSerializer):
    class Meta:
        model = TableGroup
        fields = ['id', 'name', 'use_restaurant_fee', 'service_charge_percent']
        read_only_fields = ['id']


class TableGroupResponse(serializers.ModelSerializer):
    class Meta:
        model = TableGroup
        fields = [
            'id', 'name', 'use_restaurant_fee', 'service_charge_percent',
            'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class TableGroupCreateRequest(serializers.ModelSerializer):
    class Meta:
        model = TableGroup
        fields = ['id', 'name', 'use_restaurant_fee', 'service_charge_percent']
        read_only_fields = ['id']

    def validate(self, attrs):
        use_restaurant_fee = attrs.get('use_restaurant_fee', True)
        if not use_restaurant_fee and attrs.get('service_charge_percent') is None:
            raise serializers.ValidationError(
                {'service_charge_percent': 'Укажите процент сбора для группы.'}
            )
        return attrs


class TableGroupUpdateRequest(serializers.ModelSerializer):
    class Meta:
        model = TableGroup
        fields = ['id', 'name', 'use_restaurant_fee', 'service_charge_percent']
        read_only_fields = ['id']

    def validate(self, attrs):
        instance = self.instance
        use_restaurant_fee = attrs.get(
            'use_restaurant_fee', instance.use_restaurant_fee if instance else True
        )
        percent = attrs.get(
            'service_charge_percent', instance.service_charge_percent if instance else None
        )
        if not use_restaurant_fee and percent is None:
            raise serializers.ValidationError(
                {'service_charge_percent': 'Укажите процент сбора для группы.'}
            )
        return attrs
