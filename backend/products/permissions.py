from rest_framework import permissions


class IsSellerOrReadOnly(permissions.BasePermission):
    """Anyone authenticated can browse; only sellers can create listings."""

    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        return request.method in permissions.SAFE_METHODS or request.user.is_seller


class IsListingOwnerOrReadOnly(permissions.BasePermission):
    """Only the seller who created a listing can modify or delete it."""

    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True
        return obj.seller_id == request.user.id
