from rest_framework import permissions

class IsCafeOwner(permissions.BasePermission):
    message = "شما مجاز به انجام این عملیات نیستید."

    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role == 'صاحب کافه'
