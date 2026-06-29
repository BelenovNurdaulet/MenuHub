from rest_framework.permissions import BasePermission


class IsSuperAdmin(BasePermission):
    """Полный доступ ко всей системе: superadmin или Django-суперпользователь."""

    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and (request.user.role == 'superadmin' or request.user.is_superuser)
        )


class IsAdmin(BasePermission):
    """
    Администратор текущего ресторана или superadmin.

    - SuperAdmin: доступ везде.
    - Admin: доступ только к своему ресторану (request.restaurant == user.restaurant).
    """

    def has_permission(self, request, view):
        if not (request.user and request.user.is_authenticated):
            return False
        if request.user.is_superuser or request.user.role == 'superadmin':
            return True
        if request.user.role != 'admin':
            return False
        restaurant = getattr(request, 'restaurant', None)
        if restaurant is None:
            return False
        return request.user.restaurant_id == restaurant.id
