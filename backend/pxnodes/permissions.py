from rest_framework import permissions


class IsOwnerPermission(permissions.BasePermission):
    """
    Object-level permission to only allow owners to access or modify their own objects.

    Transitional shim: checks `created_by` first (renamed provenance field),
    falling back to `owner` for models that have not been renamed yet.
    """

    def has_object_permission(self, request, view, obj):
        owner_field = getattr(obj, "created_by", None) or getattr(obj, "owner", None)
        return owner_field == request.user
