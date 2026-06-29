from drf_spectacular.utils import extend_schema, extend_schema_view

restaurant_schema = extend_schema_view(
    list=extend_schema(tags=['Restaurants'], summary='Список ресторанов'),
    retrieve=extend_schema(tags=['Restaurants'], summary='Детали ресторана'),
    create=extend_schema(tags=['Restaurants'], summary='Создать ресторан'),
    partial_update=extend_schema(tags=['Restaurants'], summary='Обновить ресторан'),
    destroy=extend_schema(tags=['Restaurants'], summary='Удалить ресторан'),
)
