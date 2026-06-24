from .models import Table, TableRequest, TableRequestType

class TableRequestService:
    @staticmethod
    def create(token: str, type_code: str, comment: str = '') -> TableRequest:
        table = Table.objects.filter(token=token, is_active=True).first()
        if not table:
            raise ValueError('Invalid or inactive table token.')

        request_type = TableRequestType.objects.filter(code=type_code, is_active=True).first()
        if not request_type:
            raise ValueError('Invalid or inactive request type.')

        return TableRequest.objects.create(
            table=table,
            request_type=request_type,
            comment=comment,
        )

    @staticmethod
    def update_status(pk: int, status: str) -> TableRequest:
        request = TableRequest.objects.select_related('table', 'request_type').get(pk=pk)
        request.status = status
        request.save(update_fields=['status', 'updated_at'])
        return request