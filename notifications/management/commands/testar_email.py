"""
Comando Django para testar envio de email.

Uso:
    python manage.py testar_email destinatario@email.com
    python manage.py testar_email destinatario@email.com "Assunto customizado"
"""
from django.core.management.base import BaseCommand
from notifications.models import Notification
from notifications.services import NotificationService


class Command(BaseCommand):
    help = 'Envia um email de teste para verificar se o sistema está funcionando'

    def add_arguments(self, parser):
        parser.add_argument(
            'email',
            type=str,
            help='Email do destinatário'
        )
        parser.add_argument(
            '--assunto',
            type=str,
            default='Teste NotifySystem - Sistema de Notificações',
            help='Assunto do email (opcional)'
        )
        parser.add_argument(
            '--mensagem',
            type=str,
            default=None,
            help='Mensagem customizada (opcional)'
        )

    def handle(self, *args, **options):
        email = options['email']
        assunto = options['assunto']
        mensagem = options['mensagem']
        
        if not mensagem:
            mensagem = """
Olá!

Este é um email de teste do sistema NotifySystem.

Se você está recebendo esta mensagem, significa que o sistema de 
notificações está funcionando corretamente!

Detalhes técnicos:
- Django Rest Framework
- API Brevo para envio de emails
- Banco de dados SQLite

Sistema desenvolvido como projeto de faculdade.

---
NotifySystem - Sistema de Notificações
"""
        
        self.stdout.write('='*60)
        self.stdout.write(self.style.SUCCESS('TESTE DE ENVIO DE EMAIL'))
        self.stdout.write('='*60)
        self.stdout.write(f'\nDestinatário: {email}')
        self.stdout.write(f'Assunto: {assunto}')
        self.stdout.write('\nEnviando email...')
        
        try:
            service = NotificationService()
            notification, success = service.create_and_send_notification(
                recipient_email=email,
                subject=assunto,
                message=mensagem
            )
            
            self.stdout.write('\n' + '='*60)
            
            if success:
                self.stdout.write(self.style.SUCCESS('\n✓ EMAIL ENVIADO COM SUCESSO!'))
                self.stdout.write(f'\nID da notificação: {notification.id}')
                self.stdout.write(f'Status: {notification.status}')
                self.stdout.write(f'\nVerifique o email em: {email}')
                self.stdout.write('\nSe não aparecer, verifique:')
                self.stdout.write('  - Pasta SPAM')
                self.stdout.write('  - Aba Promoções (Gmail)')
                self.stdout.write('  - Aguarde alguns minutos')
            else:
                self.stdout.write(self.style.ERROR('\n✗ ERRO AO ENVIAR EMAIL'))
                self.stdout.write(f'\nErro: {notification.error_message}')
                self.stdout.write(f'\nNotificação salva com ID: {notification.id}')
            
            self.stdout.write('\n' + '='*60)
            
            # Estatísticas
            total = Notification.objects.count()
            sent = Notification.objects.filter(status='sent').count()
            failed = Notification.objects.filter(status='failed').count()
            
            self.stdout.write(f'\nESTATÍSTICAS:')
            self.stdout.write(f'  Total: {total} | Enviados: {sent} | Falhas: {failed}')
            self.stdout.write('='*60)
            
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'\n✗ ERRO: {str(e)}'))
            raise

