# permissions.py
from rest_framework.permissions import BasePermission
from reservations.models import Session
from users.models import User


class IsCafeOwner(BasePermission):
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


class IsCafeOwnerOrEmployee(BasePermission):
    def has_permission(self, request, view):
        # چک کردن لاگین بودن کاربر
        if not request.user or not request.user.is_authenticated:
            return False

        # گرفتن session_id از ورودی
        session_id = request.data.get('session_id')
        if not session_id:
            return False

        # پیدا کردن جلسه
        try:
            session = Session.objects.get(session_id=session_id)
        except Session.DoesNotExist:
            return False

        # گرفتن کافه مرتبط با جلسه
        session_cafe = session.table.cafe

        # چک کردن نقش کاربر و کافه
        if request.user.role == 'ادمین':
            return True  # ادمین‌ها دسترسی کامل دارن
        if request.user.role in ['صاحب کافه', 'کارمند'] and request.user.cafe == session_cafe:
            return True  # صاحب کافه یا کارمند با کافه منطبق
        return False