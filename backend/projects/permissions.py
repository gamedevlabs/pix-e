from rest_framework import permissions

from .models import Project, ProjectRole
from .services.membership import has_role
from .utils import get_current_project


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

    Also guards ``create`` (POST) at the view level, since
    ``has_object_permission`` is never called when there is no existing object.
    """

    project_attr: str = "project"

    def _resolve_project(self, obj) -> Project:
        target = obj
        for part in self.project_attr.split("."):
            target = getattr(target, part)
        return target

    def has_permission(self, request, view):
        # On create there is no object yet, so has_object_permission never
        # fires.  Guard unsafe methods against the user's current project.
        if request.method in permissions.SAFE_METHODS:
            return True
        project = get_current_project(request.user)
        if project is None:
            return False
        return has_role(request.user, project, ProjectRole.MEMBER)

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

    Also guards ``create`` (POST) at the view level.
    """

    project_attr: str = "project"

    def _resolve_project(self, obj) -> Project:
        target = obj
        for part in self.project_attr.split("."):
            target = getattr(target, part)
        return target

    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return True
        project = get_current_project(request.user)
        if project is None:
            return False
        return has_role(request.user, project, ProjectRole.ADMIN)

    def has_object_permission(self, request, view, obj):
        project = self._resolve_project(obj)
        return has_role(request.user, project, ProjectRole.ADMIN)
