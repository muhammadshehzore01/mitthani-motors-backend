# core/permissions.py
from rest_framework import permissions

class IsOwnerOrReadOnly(permissions.BasePermission):
    """
    Allows access only to owners for unsafe methods.
    """

    def has_object_permission(self, request, view, obj):
        # Read-only allowed
        if request.method in permissions.SAFE_METHODS:
            return True
        # Check if object has user attribute
        owner = getattr(obj, "user", None)
        if owner is None:
            return False
        return owner == request.user
