from rest_framework import serializers

from projects.utils import get_current_project
from pxcharts.serializers import PxChartSerializer

from .models import (
    PxComponent,
    PxComponentDefinition,
    PxKeyAssignment,
    PxKeyDefinition,
    PxLockDefinition,
    PxNode,
)


class PxComponentSerializer(serializers.ModelSerializer):
    class Meta:
        model = PxComponent
        fields = "__all__"

    def validate(self, attrs):
        # A component links a node to a component definition; both must belong
        # to the same project. Resolve each from the incoming data or, when
        # unchanged, from the existing instance.
        node = attrs.get("node") or getattr(self.instance, "node", None)
        definition = attrs.get("definition") or getattr(
            self.instance, "definition", None
        )
        if node is not None and definition is not None:
            if node.project_id != definition.project_id:
                raise serializers.ValidationError(
                    "The component definition must belong to the same project as the node."
                )
        return attrs

    def update(self, instance, validated_data):
        if "id" in validated_data and validated_data["id"] != instance.id:
            raise serializers.ValidationError(
                {"id": "Cannot update ID after creation."}
            )
        return super().update(instance, validated_data)


class PxComponentDefinitionSerializer(serializers.ModelSerializer):
    class Meta:
        model = PxComponentDefinition
        fields = "__all__"
        read_only_fields = ["project"]

    def update(self, instance, validated_data):
        if "id" in validated_data and validated_data["id"] != instance.id:
            raise serializers.ValidationError(
                {"id": "Cannot update ID after creation."}
            )
        return super().update(instance, validated_data)


class PxKeyAssignmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = PxKeyAssignment
        fields = "__all__"

    def validate(self, attrs):
        # A key assignment links a node to a key definition; both must belong
        # to the same project. Resolve each from the incoming data or, when
        # unchanged, from the existing instance.
        node = attrs.get("node") or getattr(self.instance, "node", None)
        definition = attrs.get("definition") or getattr(
            self.instance, "definition", None
        )
        if node is not None and definition is not None:
            if node.project_id != definition.project_id:
                raise serializers.ValidationError(
                    "The key definition must belong to the same project as the node."
                )
        return attrs

    def update(self, instance, validated_data):
        if "id" in validated_data and validated_data["id"] != instance.id:
            raise serializers.ValidationError(
                {"id": "Cannot update ID after creation."}
            )
        return super().update(instance, validated_data)


class PxKeyDefinitionSerializer(serializers.ModelSerializer):
    class Meta:
        model = PxKeyDefinition
        fields = "__all__"
        read_only_fields = ["project"]

    def update(self, instance, validated_data):
        if "id" in validated_data and validated_data["id"] != instance.id:
            raise serializers.ValidationError(
                {"id": "Cannot update ID after creation."}
            )
        return super().update(instance, validated_data)


class PxNodeSerializer(serializers.ModelSerializer):
    class Meta:
        model = PxNode
        fields = [
            "id",
            "name",
            "description",
            "created_by",
            "project",
            "updated_at",
            "created_at",
        ]
        read_only_fields = ["created_by", "project", "created_at", "updated_at"]

    def update(self, instance, validated_data):
        if "id" in validated_data and validated_data["id"] != instance.id:
            raise serializers.ValidationError(
                {"id": "Cannot update ID after creation."}
            )
        return super().update(instance, validated_data)


class PxNodeDetailSerializer(serializers.ModelSerializer):
    id = serializers.UUIDField(required=True)
    components = PxComponentSerializer(many=True, read_only=True)
    keys = PxKeyAssignmentSerializer(many=True, read_only=True)
    charts = PxChartSerializer(many=True, read_only=True)

    class Meta:
        model = PxNode
        fields = [
            "id",
            "name",
            "description",
            "components",
            "keys",
            "charts",
            "created_by",
            "project",
            "updated_at",
            "created_at",
        ]
        read_only_fields = ["created_by", "project", "created_at", "updated_at"]

    def update(self, instance, validated_data):
        if "id" in validated_data and validated_data["id"] != instance.id:
            raise serializers.ValidationError(
                {"id": "Cannot update ID after creation."}
            )
        return super().update(instance, validated_data)


class PxLockDefinitionSerializer(serializers.ModelSerializer):
    class Meta:
        model = PxLockDefinition
        fields = "__all__"
        read_only_fields = ["project"]

    def validate_unlocked_by(self, value):
        # The lock's project is injected by the view (read-only), so resolve
        # the target project from the instance on update, or the current
        # project on create. Every referenced key must belong to that project.
        if self.instance is not None:
            project = self.instance.project
        else:
            request = self.context.get("request")
            project = get_current_project(request.user) if request else None

        for key in value:
            if key.project_id != (project.id if project else None):
                raise serializers.ValidationError(
                    "All unlocked_by keys must belong to the same project as the lock."
                )
        return value

    def update(self, instance, validated_data):
        if "id" in validated_data and validated_data["id"] != instance.id:
            raise serializers.ValidationError(
                {"id": "Cannot update ID after creation."}
            )
        return super().update(instance, validated_data)
