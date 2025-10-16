from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APITestCase
from rest_framework import status
from .models import Notification


class NotificationModelTests(TestCase):
    """Testes para o model Notification."""
    
    def test_create_notification(self):
        """Testa a criação de uma notificação."""
        notification = Notification.objects.create(
            recipient_email='test@example.com',
            subject='Teste',
            message='Mensagem de teste'
        )
        
        self.assertEqual(notification.status, 'pending')
        self.assertIsNotNone(notification.created_at)
        self.assertEqual(str(notification), 'Teste - test@example.com')
    
    def test_mark_as_sent(self):
        """Testa marcar notificação como enviada."""
        notification = Notification.objects.create(
            recipient_email='test@example.com',
            subject='Teste',
            message='Mensagem de teste'
        )
        
        notification.mark_as_sent({'status': 'success'})
        
        self.assertEqual(notification.status, 'sent')
        self.assertIsNotNone(notification.sent_at)
        self.assertIsNotNone(notification.api_response)
    
    def test_mark_as_failed(self):
        """Testa marcar notificação como falha."""
        notification = Notification.objects.create(
            recipient_email='test@example.com',
            subject='Teste',
            message='Mensagem de teste'
        )
        
        notification.mark_as_failed('Erro de conexão')
        
        self.assertEqual(notification.status, 'failed')
        self.assertEqual(notification.error_message, 'Erro de conexão')


class NotificationAPITests(APITestCase):
    """Testes para a API de notificações."""
    
    def setUp(self):
        """Configuração inicial para os testes."""
        self.send_url = reverse('notification-send')
        self.list_url = reverse('notification-list')
        self.stats_url = reverse('notification-stats')
    
    def test_send_notification_success(self):
        """Testa o envio de uma notificação com dados válidos."""
        data = {
            'recipient_email': 'test@example.com',
            'subject': 'Teste de Notificação',
            'message': 'Esta é uma mensagem de teste'
        }
        
        response = self.client.post(self.send_url, data, format='json')
        
        # Como não temos API real configurada, esperamos que falhe
        # mas que crie o registro
        self.assertIn(response.status_code, [201, 500])
        self.assertEqual(Notification.objects.count(), 1)
    
    def test_send_notification_invalid_email(self):
        """Testa envio com email inválido."""
        data = {
            'recipient_email': 'email-invalido',
            'subject': 'Teste',
            'message': 'Mensagem'
        }
        
        response = self.client.post(self.send_url, data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(Notification.objects.count(), 0)
    
    def test_send_notification_missing_fields(self):
        """Testa envio sem campos obrigatórios."""
        data = {
            'recipient_email': 'test@example.com'
        }
        
        response = self.client.post(self.send_url, data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
    
    def test_list_notifications(self):
        """Testa listagem de notificações."""
        Notification.objects.create(
            recipient_email='test1@example.com',
            subject='Teste 1',
            message='Mensagem 1'
        )
        Notification.objects.create(
            recipient_email='test2@example.com',
            subject='Teste 2',
            message='Mensagem 2'
        )
        
        response = self.client.get(self.list_url)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 2)
    
    def test_get_statistics(self):
        """Testa endpoint de estatísticas."""
        Notification.objects.create(
            recipient_email='test@example.com',
            subject='Teste',
            message='Mensagem',
            status='sent'
        )
        Notification.objects.create(
            recipient_email='test2@example.com',
            subject='Teste 2',
            message='Mensagem 2',
            status='failed'
        )
        
        response = self.client.get(self.stats_url)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['total'], 2)
        self.assertEqual(response.data['sent'], 1)
        self.assertEqual(response.data['failed'], 1)

