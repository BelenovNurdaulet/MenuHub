from rest_framework import viewsets
from rest_framework.filters import SearchFilter
from rest_framework.permissions import AllowAny

from MenuHub.core.http.mixins import TenantViewSetMixin
from MenuHub.core.http.pagination import StandardPagination
from MenuHub.core.http.permissions import IsAdmin
from MenuHub.core.i18n.lang import get_lang
from .models import Promotion
from .schemas import promotion_schema
from .serializers import PromotionCreateRequest, PromotionListResponse, PromotionResponse, PromotionUpdateRequest


@promotion_schema
class PromotionViewSet(TenantViewSetMixin, viewsets.ModelViewSet):
    queryset = Promotion.objects.prefetch_related('targets__dish', 'targets__category').all()
    http_method_names = ['get', 'post', 'patch', 'delete']
    pagination_class = StandardPagination
    filter_backends = [SearchFilter]
    search_fields = [
        'title_ru', 'title_kz', 'title_en',
        'description_ru', 'description_kz', 'description_en',
    ]

    def get_serializer_context(self):
        ctx = super().get_serializer_context()
        ctx['lang'] = get_lang(self.request)
        return ctx

    def get_permissions(self):
        if self.action in ('create', 'partial_update', 'destroy'):
            return [IsAdmin()]
        return [AllowAny()]

    def get_serializer_class(self):
        if self.action == 'list':
            return PromotionListResponse
        if self.action == 'create':
            return PromotionCreateRequest
        if self.action == 'partial_update':
            return PromotionUpdateRequest
        return PromotionResponse
