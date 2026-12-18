from rest_framework.exceptions import ValidationError

from projects.models import Project
from projects.serializers import ProjectTransferSerializer
from projects.services.membership import create_owner_membership
from pxcharts.services.transfer import import_project_data as import_chart_data
from pxnodes.services.transfer import import_project_data as import_node_data

SUPPORTED_VERSION = 1


def import_project_data(payload, owner):
    version = payload.get("version")

    if version != SUPPORTED_VERSION:
        raise ValidationError(f"Unsupported export version: {version}")

    project_data = payload.get("project")

    if not project_data:
        raise ValidationError("Missing project data.")

    project_data["name"] = get_available_project_name(
        owner=owner, base_name=project_data["name"]
    )

    serializer = ProjectTransferSerializer(data=project_data)
    serializer.is_valid(raise_exception=True)

    project = serializer.save(owner=owner)
    create_owner_membership(project)

    node_map, lock_definitions_map = import_node_data(project, payload, owner)
    import_chart_data(project, payload, owner, node_map, lock_definitions_map)

    return project


def get_available_project_name(owner, base_name):
    existing_names = set(
        Project.objects.filter(owner=owner, name__startswith=base_name).values_list(
            "name", flat=True
        )
    )

    if base_name not in existing_names:
        return base_name

    n = 1
    while f"{base_name} ({n})" in existing_names:
        n += 1

    return f"{base_name} ({n})"
