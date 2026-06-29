import uuid

from ..models import Table, TableRequest, TableRequestType


class TableRequestService:
    @staticmethod
    def create(restaurant, token: str, type_code: str, comment: str = '') -> TableRequest:
        table = Table.objects.filter(
            restaurant=restaurant,
            token=token,
            is_active=True,
        ).first()
        if not table:
            raise ValueError('Неверный или неактивный токен стола.')

        request_type = TableRequestType.objects.filter(
            restaurant=restaurant,
            code=type_code,
            is_active=True,
        ).first()
        if not request_type:
            raise ValueError('Неверный или неактивный тип запроса.')

        return TableRequest.objects.create(table=table, request_type=request_type, comment=comment)

    @staticmethod
    def update_status(pk: uuid.UUID, status: str, restaurant=None) -> TableRequest:
        qs = TableRequest.objects.select_related('table', 'request_type')
        if restaurant is not None:
            qs = qs.filter(table__restaurant=restaurant)
        table_request = qs.get(pk=pk)
        table_request.status = status
        table_request.save(update_fields=['status', 'updated_at'])
        return table_request
