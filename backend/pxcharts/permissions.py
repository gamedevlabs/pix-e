from rest_framework import permissions

from projects.permissions import ProjectScopeAccessPermission


class IsOwner(permissions.BasePermission):
    """
    Object-level permission to only allow owners of an object to access it.
    Assumes the model instance has a `created_by` attribute.
    """

    def has_object_permission(self, request, view, obj):
        return obj.created_by == request.user


class ChartScopedAccessPermission(ProjectScopeAccessPermission):
    """
    Project access for objects whose project is reached via ``px_chart.project``
    (e.g. PxChartContainer, PxChartEdge, PxLockAssignment, PxChartPathSettings).
    """

    project_attr = "px_chart.project"
