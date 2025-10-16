from django.contrib import admin
from .models import Notification


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    """
    Configuração do admin para o model Notification.
    """
    list_display = [
        'id',
        'recipient_email',
        'subject',
        'status',
        'created_at',
        'sent_at'
    ]
    list_filter = ['status', 'created_at', 'sent_at']
    search_fields = ['recipient_email', 'subject', 'message']
    readonly_fields = ['created_at', 'updated_at', 'sent_at', 'api_response']
    
    fieldsets = (
        ('Informações Básicas', {
            'fields': ('recipient_email', 'subject', 'message')
        }),
        ('Remetente', {
            'fields': ('sender_name', 'sender_email'),
            'classes': ('collapse',)
        }),
        ('Status', {
            'fields': ('status', 'error_message')
        }),
        ('Metadados', {
            'fields': ('created_at', 'updated_at', 'sent_at', 'api_response'),
            'classes': ('collapse',)
        }),
    )
    
    def has_add_permission(self, request):
        """Desabilita a adição manual via admin."""
        return False

