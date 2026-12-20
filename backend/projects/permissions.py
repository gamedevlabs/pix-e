from rest_framework import permissions

from .models import Project, ProjectRole
from .services.membership import has_role


class ProjectAccessPermission(permissions.BasePermission):
    """
    Object-level permission based on project membership role.

    - Safe methods (GET, HEAD, OPTIONS) require at least GUEST access.
    - Unsafe methods (POST, PUT, PATCH, DELETE) require at least MEMBER access.
    - The project owner always has access.
    """

    def has_object_permission(self, request, view, obj):
        project: Project = obj
        if request.method in permissions.SAFE_METHODS:
            return has_role(request.user, project, ProjectRole.GUEST)
        return has_role(request.user, project, ProjectRole.MEMBER)


class ProjectScopeAccessPermission(permissions.BasePermission):
    """
    Access permission for objects scoped under a project.

    Resolves the project from the object via ``project_attr``, a dotted path
    relative to the object (e.g. ``"project"`` or ``"node.project"``).
    """

    project_attr: str = "project"

    def _resolve_project(self, obj) -> Project:
        target = obj
        for part in self.project_attr.split("."):
            target = getattr(target, part)
        return target

    def has_object_permission(self, request, view, obj):
        project = self._resolve_project(obj)
        if request.method in permissions.SAFE_METHODS:
            return has_role(request.user, project, ProjectRole.GUEST)
        return has_role(request.user, project, ProjectRole.MEMBER)


class ProjectAdminPermission(permissions.BasePermission):
    """
    Requires the user to be an ADMIN (or the project owner).
    Use for management actions: invite, remove, change roles.
    """

    def has_object_permission(self, request, view, obj):
        project: Project = obj
        return has_role(request.user, project, ProjectRole.ADMIN)


class ProjectScopeAdminPermission(permissions.BasePermission):
    """
    Admin permission for project scoped objects (TODO reevaluate if needed).

    Resolves the project from the object via ``project_attr``, a dotted path
    relative to the object (e.g. ``"project"`` or ``"node.project"``).
    """

    project_attr: str = "project"

    def _resolve_project(self, obj) -> Project:
        target = obj
        for part in self.project_attr.split("."):
            target = getattr(target, part)
        return target

    def has_object_permission(self, request, view, obj):
        project = self._resolve_project(obj)
        return has_role(request.user, project, ProjectRole.ADMIN)
