from rest_framework import permissions


class IsOwnerOrReadOnly(permissions.BasePermission):
    """
    Разрешение на редактирование только владельцу.
    Для публичных привычек - только чтение.
    """

    def has_object_permission(self, request, view, obj):
        # Разрешить GET, HEAD, OPTIONS запросы для публичных привычек
        if request.method in permissions.SAFE_METHODS and obj.is_public:
            return True

        # Для остальных методов проверяем владельца
        return obj.user == request.user
