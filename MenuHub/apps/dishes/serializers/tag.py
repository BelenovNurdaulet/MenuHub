from rest_framework import serializers

from ..models import Tag


class TagResponse(serializers.ModelSerializer):
    class Meta:
        model = Tag
        fields = ['slug']
