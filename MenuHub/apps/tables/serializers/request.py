from rest_framework import serializers

from .request_type import TableRequestTypeShortResponse
from .table import TableShortResponse
from ..models import TableRequest


class TableRequestResponse(serializers.ModelSerializer):
    table = TableShortResponse(read_only=True)
    request_type = TableRequestTypeShortResponse(read_only=True)

    class Meta:
        model = TableRequest
        fields = ['id', 'table', 'request_type', 'status', 'comment', 'created_at', 'updated_at']


class TableRequestCreateRequest(serializers.Serializer):
    token = serializers.CharField()
    type_code = serializers.CharField()
    comment = serializers.CharField(required=False, default='', max_length=500)


class TableRequestUpdateRequest(serializers.Serializer):
    status = serializers.ChoiceField(choices=TableRequest.Status.choices)
