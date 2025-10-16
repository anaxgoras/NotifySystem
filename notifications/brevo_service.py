import requests
import logging
from django.conf import settings

logger = logging.getLogger(__name__)


class BrevoEmailService:
    """
    Serviço específico para integração com Brevo (Sendinblue).
    """
    
    def __init__(self):
        self.api_url = getattr(settings, 'EMAIL_API_URL', 'https://api.brevo.com/v3/smtp/email')
        self.api_key = getattr(settings, 'EMAIL_API_KEY', '')
        self.default_sender_name = getattr(settings, 'EMAIL_SENDER_NAME', 'NotifySystem')
        self.default_sender_email = getattr(settings, 'EMAIL_SENDER_EMAIL', 'noreply@notifysystem.com')
    
    def send_email(self, recipient_email, subject, message, sender_name=None, sender_email=None):
        """
        Envia um email através da API do Brevo.
        
        Args:
            recipient_email (str): Email do destinatário
            subject (str): Assunto do email
            message (str): Corpo da mensagem
            sender_name (str, optional): Nome do remetente
            sender_email (str, optional): Email do remetente
            
        Returns:
            dict: Resposta da API com status e dados
        """
        if not self.api_key:
            logger.warning("EMAIL_API_KEY não configurada. Email não será enviado.")
            return {
                'success': False,
                'error': 'API key do Brevo não configurada'
            }
        
        headers = {
            'accept': 'application/json',
            'api-key': self.api_key,
            'content-type': 'application/json'
        }
        
        payload = {
            'sender': {
                'name': sender_name or self.default_sender_name,
                'email': sender_email or self.default_sender_email
            },
            'to': [
                {
                    'email': recipient_email,
                    'name': recipient_email.split('@')[0]
                }
            ],
            'subject': subject,
            'htmlContent': f'<html><body><p>{message}</p></body></html>',
            'textContent': message
        }
        
        try:
            logger.info(f"Enviando email para {recipient_email} via Brevo...")
            
            response = requests.post(
                self.api_url,
                json=payload,
                headers=headers,
                timeout=30
            )
            
            logger.info(f"Status Code: {response.status_code}")
            logger.info(f"Response: {response.text}")
            
            response.raise_for_status()
            
            return {
                'success': True,
                'status_code': response.status_code,
                'data': response.json() if response.content else {}
            }
            
        except requests.exceptions.HTTPError as e:
            error_msg = f"Erro HTTP ao enviar email via Brevo: {str(e)}"
            if e.response is not None:
                error_msg += f"\nResposta: {e.response.text}"
            logger.error(error_msg)
            return {
                'success': False,
                'error': error_msg
            }
            
        except requests.exceptions.RequestException as e:
            error_msg = f"Erro ao enviar email via Brevo: {str(e)}"
            logger.error(error_msg)
            return {
                'success': False,
                'error': error_msg
            }

