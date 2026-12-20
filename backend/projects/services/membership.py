"""
Helpers for creating and checking project memberships.
"""

from django.contrib.auth.models import User

from ..models import Project, ProjectMembership, ProjectRole

# Role hierarchy: higher value = more permissions
_ROLE_RANK: dict[str, int] = {
    ProjectRole.GUEST: 0,
    ProjectRole.MEMBER: 1,
    ProjectRole.ADMIN: 2,
}


def create_owner_membership(
    project: Project, is_current: bool = False
) -> ProjectMembership:
    """
    Create the admin membership row for a project owner.
    Should be called immediately after creating a Project.
    """
    return ProjectMembership.objects.create(
        user=project.owner,
        project=project,
        role=ProjectRole.ADMIN,
        is_current=is_current,
    )


def get_membership(user: User, project: Project) -> ProjectMembership | None:
    """Return the user's membership in the project, or None."""
    return ProjectMembership.objects.filter(user=user, project=project).first()


def has_role(user: User, project: Project, required_role: ProjectRole) -> bool:
    """
    Return True if *user* holds at least *required_role* in *project*.

    The project owner always passes, regardless of their membership row.
    """
    if user == project.owner:
        return True
    membership = get_membership(user, project)
    if membership is None:
        return False
    return _ROLE_RANK[membership.role] >= _ROLE_RANK[required_role]