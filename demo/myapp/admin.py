from django.contrib import admin
from .models import RequestTracker

@admin.register(RequestTracker)
class RequestTrackerAdmin(admin.ModelAdmin):
    list_display = ('timestamp', 'request_type', 'endpoint', 'status_code', 'response_time', 'ai_model_name')
    list_filter = ('request_type', 'status_code', 'timestamp', 'ai_model_name')
    search_fields = ('endpoint', 'ai_model_name', 'error_message')
    readonly_fields = ('timestamp',)
    
    fieldsets = (
        ('Request Info', {
            'fields': ('timestamp', 'request_type', 'endpoint', 'user')
        }),
        ('Response', {
            'fields': ('status_code', 'response_time', 'data_size', 'database_queries')
        }),
        ('AI Model', {
            'fields': ('ai_model_name',)
        }),
        ('Errors', {
            'fields': ('error_message',),
            'classes': ('collapse',)
        }),
    )
