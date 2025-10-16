import requests
import logging
from django.conf import settings
from django.db import models
from .models import Notification

logger = logging.getLogger(__name__)


class EmailService:
    """
    Serviço responsável pela integração com a API de envio de emails.
    """
    
    def __init__(self):
        self.api_url = settings.EMAIL_API_URL
        self.api_key = settings.EMAIL_API_KEY
    
    def send_email(self, recipient_email, subject, message, sender_name=None, sender_email=None):
        """
        Envia um email através da API externa.
        
        Args:
            recipient_email (str): Email do destinatário
            subject (str): Assunto do email
            message (str): Corpo da mensagem
            sender_name (str, optional): Nome do remetente
            sender_email (str, optional): Email do remetente
            
        Returns:
            dict: Resposta da API com status e dados
        """
        if not self.api_url:
            logger.warning("EMAIL_API_URL não configurada. Email não será enviado.")
            return {
                'success': False,
                'error': 'API de email não configurada'
            }
        
        headers = {
            'Content-Type': 'application/json',
        }
        
        if self.api_key:
            headers['Authorization'] = f'Bearer {self.api_key}'
        
        payload = {
            'to': recipient_email,
            'subject': subject,
            'message': message,
        }
        
        if sender_name:
            payload['from_name'] = sender_name
        
        if sender_email:
            payload['from_email'] = sender_email
        
        try:
            response = requests.post(
                self.api_url,
                json=payload,
                headers=headers,
                timeout=30
            )
            
            response.raise_for_status()
            
            return {
                'success': True,
                'status_code': response.status_code,
                'data': response.json() if response.content else {}
            }
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Erro ao enviar email: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }


class NotificationService:
    """
    Serviço de alto nível para gerenciar notificações.
    """
    
    def __init__(self):
        try:
            from .brevo_service import BrevoEmailService
            if hasattr(settings, 'EMAIL_API_KEY') and settings.EMAIL_API_KEY:
                self.email_service = BrevoEmailService()
            else:
                self.email_service = EmailService()
        except Exception:
            self.email_service = EmailService()
    
    def create_and_send_notification(self, recipient_email, subject, message, 
                                     sender_name=None, sender_email=None):
        """
        Cria uma notificação no banco de dados e tenta enviá-la.
        
        Args:
            recipient_email (str): Email do destinatário
            subject (str): Assunto
            message (str): Mensagem
            sender_name (str, optional): Nome do remetente
            sender_email (str, optional): Email do remetente
            
        Returns:
            tuple: (Notification object, bool success)
        """
        notification = Notification.objects.create(
            recipient_email=recipient_email,
            subject=subject,
            message=message,
            sender_name=sender_name or '',
            sender_email=sender_email or '',
            status='pending'
        )
        
        result = self.email_service.send_email(
            recipient_email=recipient_email,
            subject=subject,
            message=message,
            sender_name=sender_name,
            sender_email=sender_email
        )
        
        if result.get('success'):
            notification.mark_as_sent(api_response=result)
            return notification, True
        else:
            error_msg = result.get('error', 'Erro desconhecido ao enviar email')
            notification.mark_as_failed(error_message=error_msg)
            return notification, False
    
    def get_statistics(self):
        """
        Retorna estatísticas sobre as notificações.
        
        Returns:
            dict: Estatísticas de notificações
        """
        from django.db.models import Count
        
        stats = Notification.objects.aggregate(
            total=Count('id'),
            sent=Count('id', filter=models.Q(status='sent')),
            failed=Count('id', filter=models.Q(status='failed')),
            pending=Count('id', filter=models.Q(status='pending'))
        )
        
        return stats

