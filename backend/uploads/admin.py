from django.contrib import admin

from .models import FileSecurityScan


@admin.register(FileSecurityScan)
class FileSecurityScanAdmin(admin.ModelAdmin):
    list_display = ('id', 'file_name', 'verdict', 'engine', 'user_id', 'created_at')
    list_filter = ('verdict', 'engine', 'created_at')
    search_fields = ('file_name', 'sha256', 'user_id')
    readonly_fields = (
        'user_id', 'file_name', 'sha256', 'verdict', 'threat_name', 'engine',
        'engine_version', 'policy_flags', 'document_type', 'confidence_score', 'created_at',
    )
    fields = readonly_fields

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
