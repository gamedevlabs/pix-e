from django.contrib import admin

# Register your models here.
from .models import (
    Project,
)

@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ("name", "owner", "created_at", "updated_at")
    list_filter = ("is_current",)
    search_fields = ("name", "description", "owner__username")
    ordering = ("-updated_at",)