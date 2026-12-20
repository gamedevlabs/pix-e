from rest_framework import permissions

from projects.permissions import ProjectScopeAccessPermission


class IsOwnerPermission(permissions.BasePermission):
    """
    Object-level permission to only allow owners to access or modify their own objects.
    """

    def has_object_permission(self, request, view, obj):
        return obj.created_by == request.user


class NodeScopedAccessPermission(ProjectScopeAccessPermission):
    """
    Project access for objects whose project is reached via ``node.project``
    (e.g. PxComponent, PxKeyAssignment).
    """

    project_attr = "node.project"
