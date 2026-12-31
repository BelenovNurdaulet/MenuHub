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


def is_restaurant_staff(user, restaurant) -> bool:
    """Сотрудник (admin/waiter) именно этого ресторана либо superadmin."""
    if not (user and user.is_authenticated):
        return False
    if user.is_superuser or user.role == 'superadmin':
        return True
    return restaurant is not None and user.restaurant_id == restaurant.id


class IsRestaurantStaff(BasePermission):
    """
    Любой сотрудник текущего ресторана или superadmin.

    Для tenant-маршрутов одного IsAuthenticated мало: он пускает сотрудника ресторана A
    к данным ресторана B.
    """

    def has_permission(self, request, view):
        return is_restaurant_staff(request.user, getattr(request, 'restaurant', None))
