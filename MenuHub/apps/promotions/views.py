from rest_framework import viewsets
from rest_framework.permissions import AllowAny

from MenuHub.permissions import IsAdmin
from .models import Promotion
from .schemas import promotion_schema
from .serializers import PromotionCreateRequest, PromotionResponse, PromotionUpdateRequest


@promotion_schema
class PromotionViewSet(viewsets.ModelViewSet):
    queryset = Promotion.objects.prefetch_related('dishes', 'categories').all()
    http_method_names = ['get', 'post', 'patch', 'delete']

    def get_permissions(self):
        if self.action in ('create', 'partial_update', 'destroy'):
            return [IsAdmin()]
        return [AllowAny()]

    def get_serializer_class(self):
        if self.action == 'create':
            return PromotionCreateRequest
        if self.action == 'partial_update':
            return PromotionUpdateRequest
        return PromotionResponse
