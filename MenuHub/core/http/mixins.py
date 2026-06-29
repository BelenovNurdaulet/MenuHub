class TenantViewSetMixin:
    """
    Примесь для ViewSet-ов, работающих в контексте конкретного ресторана.

    - get_queryset() автоматически фильтрует по request.restaurant
    - perform_create() сохраняет объект с restaurant=request.restaurant

    Модель должна иметь поле ForeignKey на Restaurant с именем 'restaurant'.
    """

    def get_queryset(self):
        qs = super().get_queryset()
        restaurant = getattr(self.request, 'restaurant', None)
        if restaurant is None:
            return qs.none()
        return qs.filter(restaurant=restaurant)

    def perform_create(self, serializer):
        serializer.save(restaurant=self.request.restaurant)
