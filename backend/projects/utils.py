from django.contrib.auth.models import User

from .models import Project, ProjectMembership


def get_current_project(user: User) -> Project | None:
    """Return the user's current project via their membership, or None."""
    membership = ProjectMembership.objects.filter(
        user=user, is_current=True
    ).select_related("project").first()
    return membership.project if membership else None
