from rest_framework import permissions


class IsOwnerPermission(permissions.BasePermission):
    """
    Object-level permission to only allow owners to access or modify their own objects.
    """

    def has_object_permission(self, request, view, obj):
        return obj.created_by == request.user
