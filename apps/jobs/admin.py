from django.contrib import admin
from django.utils.html import format_html
from apps.jobs.models import Job, JobLog


@admin.register(Job)
class JobAdmin(admin.ModelAdmin):
    """Admin interface for Job model."""
    
    list_display = (
        'id',
        'job_name',
        'owner',
        'job_type',
        'status_badge',
        'priority',
        'retry_count',
        'created_at',
        'processing_time',
    )
    list_filter = ('status', 'priority', 'job_type', 'created_at')
    search_fields = ('job_name', 'owner__username', 'id')
    readonly_fields = (
        'id',
        'celery_task_id',
        'created_at',
        'started_at',
        'completed_at',
        'retry_count',
        'processing_time',
    )
    fieldsets = (
        ('Basic Information', {
            'fields': ('id', 'owner', 'job_name', 'job_type')
        }),
        ('Configuration', {
            'fields': ('payload', 'priority')
        }),
        ('Status', {
            'fields': ('status', 'retry_count', 'error_message')
        }),
        ('Processing', {
            'fields': ('celery_task_id', 'created_at', 'started_at', 'completed_at', 'processing_time')
        }),
        ('Result', {
            'fields': ('result',),
            'classes': ('collapse',)
        }),
    )
    ordering = ('-created_at',)
    
    def status_badge(self, obj):
        """Display status as a colored badge."""
        colors = {
            'pending': '#FFA500',      # Orange
            'queued': '#87CEEB',       # Sky Blue
            'processing': '#87CEEB',   # Sky Blue
            'completed': '#90EE90',    # Light Green
            'failed': '#FF6B6B',       # Light Red
        }
        color = colors.get(obj.status, '#808080')
        return format_html(
            '<span style="background-color: {}; padding: 3px 10px; border-radius: 3px; color: white;">{}</span>',
            color,
            obj.get_status_display()
        )
    status_badge.short_description = 'Status'
    
    def processing_time(self, obj):
        """Display processing time."""
        if obj.processing_time:
            return f"{obj.processing_time:.2f}s"
        return "N/A"
    processing_time.short_description = 'Processing Time'


@admin.register(JobLog)
class JobLogAdmin(admin.ModelAdmin):
    """Admin interface for JobLog model."""
    
    list_display = ('id', 'job', 'action', 'timestamp')
    list_filter = ('action', 'timestamp')
    search_fields = ('job__job_name', 'message')
    readonly_fields = ('timestamp', 'job', 'action', 'message')
    ordering = ('-timestamp',)
    
    def has_add_permission(self, request):
        """Prevent adding logs from admin (only programmatically)."""
        return False
    
    def has_delete_permission(self, request, obj=None):
        """Allow deletion only for admins."""
        return request.user.is_superuser
