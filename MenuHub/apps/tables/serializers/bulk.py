from rest_framework import serializers


class BulkTableIdsRequest(serializers.Serializer):
    ids = serializers.ListField(child=serializers.IntegerField(), allow_empty=False)


class BulkTableStatusRequest(BulkTableIdsRequest):
    is_active = serializers.BooleanField()


class BulkDeleteResponse(serializers.Serializer):
    deleted_ids = serializers.ListField(child=serializers.IntegerField())
    skipped_ids = serializers.ListField(child=serializers.IntegerField())


class BulkStatusResponse(serializers.Serializer):
    updated_ids = serializers.ListField(child=serializers.IntegerField())
    skipped_ids = serializers.ListField(child=serializers.IntegerField())
