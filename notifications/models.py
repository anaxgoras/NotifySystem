from django.db import models
from django.utils import timezone


class Notification(models.Model):
    """
    Model para armazenar histórico de notificações enviadas.
    """
    STATUS_CHOICES = [
        ('pending', 'Pendente'),
        ('sent', 'Enviado'),
        ('failed', 'Falhou'),
    ]
    
    recipient_email = models.EmailField(verbose_name='Email do Destinatário')
    subject = models.CharField(max_length=255, verbose_name='Assunto')
    message = models.TextField(verbose_name='Mensagem')
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending',
        verbose_name='Status'
    )
    
    sender_name = models.CharField(
        max_length=100,
        blank=True,
        null=True,
        verbose_name='Nome do Remetente'
    )
    sender_email = models.EmailField(
        blank=True,
        null=True,
        verbose_name='Email do Remetente'
    )
    
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Criado em')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Atualizado em')
    sent_at = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name='Enviado em'
    )
    
    api_response = models.JSONField(
        null=True,
        blank=True,
        verbose_name='Resposta da API'
    )
    error_message = models.TextField(
        blank=True,
        null=True,
        verbose_name='Mensagem de Erro'
    )
    
    class Meta:
        db_table = 'notifications'
        verbose_name = 'Notificação'
        verbose_name_plural = 'Notificações'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['-created_at']),
            models.Index(fields=['status']),
            models.Index(fields=['recipient_email']),
        ]
    
    def __str__(self):
        return f"{self.subject} - {self.recipient_email}"
    
    def mark_as_sent(self, api_response=None):
        """Marca a notificação como enviada."""
        self.status = 'sent'
        self.sent_at = timezone.now()
        if api_response:
            self.api_response = api_response
        self.save()
    
    def mark_as_failed(self, error_message):
        """Marca a notificação como falha."""
        self.status = 'failed'
        self.error_message = error_message
        self.save()

