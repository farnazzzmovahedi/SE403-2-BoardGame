# permissions.py
from rest_framework import permissions
from users.models import User


class IsCafeOwner(permissions.BasePermission):
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        # Get pk from URL (used by router)
        cafe_id = view.kwargs.get('pk')  # تغییر از 'cafe_id' به 'pk'
        user = request.user
        # Check if user is associated with the cafe and has the CAFE_OWNER role
        return (
            user.cafe_id == int(cafe_id) and  # تبدیل cafe_id به int برای مقایسه
            user.role == User.Role.CAFE_OWNER
        )
