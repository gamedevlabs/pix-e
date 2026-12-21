from rest_framework import serializers

from .models import Project, ProjectMembership


class ProjectSerializer(serializers.ModelSerializer):
    is_current = serializers.SerializerMethodField()
    role = serializers.SerializerMethodField()
    owner = serializers.StringRelatedField()

    class Meta:
        model = Project
        fields = [
            "id",
            "name",
            "description",
            "genres",
            "target_platforms",
            "is_current",
            "role",
            "owner",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "owner", "created_at", "updated_at"]

    def validate_genres(self, value):
        if not isinstance(value, list):
            raise serializers.ValidationError("Genres must be a list.")

        if not all(isinstance(item, str) for item in value):
            raise serializers.ValidationError("Each genre must be a string.")

        return value

    def get_is_current(self, obj: Project) -> bool:
        request = self.context.get("request")
        if not request or not getattr(request, "user", None):
            return False
        return ProjectMembership.objects.filter(
            user=request.user, project=obj, is_current=True
        ).exists()

    def get_role(self, obj: Project) -> str | None:
        request = self.context.get("request")
        if (
            not request
            or not getattr(request, "user", None)
            or not request.user.is_authenticated
        ):
            return None
        if request.user.id == obj.owner_id:
            return "owner"
        for membership in obj.memberships.all():
            if membership.user_id == request.user.id:
                return membership.role
        return None


class ProjectTransferSerializer(serializers.ModelSerializer):
    class Meta:
        model = Project
        fields = [
            "name",
            "description",
            "genres",
            "target_platforms",
        ]

    def validate_genres(self, value):
        if not isinstance(value, list):
            raise serializers.ValidationError("Genres must be a list.")

        if not all(isinstance(item, str) for item in value):
            raise serializers.ValidationError("Each genre must be a string.")

        return value
