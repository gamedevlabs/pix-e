from django.contrib.auth.models import User
from django.db import models


# Create your models here.
class Project(models.Model):
    """
    Represents a project that groups a game concept, pillars, charts, and nodes.
    """

    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name="projects")
    name = models.CharField(max_length=255, blank=True, default="")
    description = models.TextField(blank=True, default="")
    is_current = models.BooleanField(
        default=False, help_text="Whether this is the user's current project"
    )

    genres = models.JSONField(default=list, blank=True)

    target_platforms = models.JSONField(default=list, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "projects_project"
        ordering = ["-updated_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["owner"],
                condition=models.Q(is_current=True),
                name="one_current_project_per_user",
            )
        ]

    def __str__(self) -> str:
        return f"{self.owner.username}'s project: {self.name or 'Untitled'}"


class ProjectRole(models.TextChoices):
    ADMIN = "admin", "Admin"
    MEMBER = "member", "Member"
    GUEST = "guest", "Guest"


class ProjectMembership(models.Model):
    """
    Links a user to a project with a specific role.
    """

    user = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="project_memberships"
    )
    project = models.ForeignKey(
        Project, on_delete=models.CASCADE, related_name="memberships"
    )
    role = models.CharField(
        max_length=20, choices=ProjectRole.choices, default=ProjectRole.MEMBER
    )
    joined_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "projects_membership"
        constraints = [
            models.UniqueConstraint(
                fields=["user", "project"],
                name="one_membership_per_user_per_project",
            )
        ]
        ordering = ["-joined_at"]

    def __str__(self) -> str:
        return f"{self.user.username} ({self.role}) in {self.project.name or 'Untitled'}"
