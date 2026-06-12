from rest_framework import permissions


class IsBuyer(permissions.BasePermission):
    """Cart and checkout are buyer-only features."""

    message = 'Only buyers can perform this action.'

    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.is_buyer
