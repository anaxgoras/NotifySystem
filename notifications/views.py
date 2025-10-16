from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.db.models import Count, Q
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi

from .models import Notification
from .serializers import (
    NotificationSerializer,
    SendNotificationSerializer,
    NotificationStatsSerializer
)
from .services import NotificationService


class NotificationViewSet(viewsets.ModelViewSet):
    """
    ViewSet para gerenciar notificações.
    
    Endpoints:
    - GET /api/notifications/ - Lista todas as notificações
    - POST /api/notifications/ - Cria uma nova notificação (sem enviar)
    - GET /api/notifications/{id}/ - Detalhes de uma notificação
    - PUT /api/notifications/{id}/ - Atualiza uma notificação
    - DELETE /api/notifications/{id}/ - Remove uma notificação
    - POST /api/notifications/send/ - Envia uma notificação por email
    - GET /api/notifications/stats/ - Estatísticas de notificações
    """
    queryset = Notification.objects.all()
    serializer_class = NotificationSerializer
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.notification_service = NotificationService()
    
    @swagger_auto_schema(
        method='post',
        request_body=SendNotificationSerializer,
        responses={
            201: openapi.Response(
                description="Notificação enviada com sucesso",
                schema=NotificationSerializer
            ),
            400: 'Dados inválidos',
            500: 'Erro ao enviar notificação'
        },
        operation_description="""
        Envia uma notificação por email e registra no banco de dados.
        
        O remetente (sender) é configurado automaticamente a partir do arquivo .env:
        - EMAIL_SENDER_NAME
        - EMAIL_SENDER_EMAIL
        
        Você só precisa informar:
        - recipient_email: Quem vai receber
        - subject: Assunto
        - message: Mensagem
        """
    )
    @action(detail=False, methods=['post'])
    def send(self, request):
        """
        Endpoint principal para envio de notificações.
        Valida os parâmetros, cria o registro e envia o email.
        """
        serializer = SendNotificationSerializer(data=request.data)
        
        if not serializer.is_valid():
            return Response(
                {
                    'success': False,
                    'errors': serializer.errors
                },
                status=status.HTTP_400_BAD_REQUEST
            )
        
        validated_data = serializer.validated_data
        
        notification, success = self.notification_service.create_and_send_notification(
            recipient_email=validated_data['recipient_email'],
            subject=validated_data['subject'],
            message=validated_data['message'],
            sender_name=None,
            sender_email=None
        )
        
        notification_data = NotificationSerializer(notification).data
        
        if success:
            return Response(
                {
                    'success': True,
                    'message': 'Notificação enviada com sucesso',
                    'data': notification_data
                },
                status=status.HTTP_201_CREATED
            )
        else:
            return Response(
                {
                    'success': False,
                    'message': 'Falha ao enviar notificação',
                    'error': notification.error_message,
                    'data': notification_data
                },
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
    @swagger_auto_schema(
        method='get',
        responses={
            200: NotificationStatsSerializer
        },
        operation_description="Retorna estatísticas sobre as notificações enviadas"
    )
    @action(detail=False, methods=['get'])
    def stats(self, request):
        """
        Retorna estatísticas sobre as notificações.
        """
        stats = Notification.objects.aggregate(
            total=Count('id'),
            sent=Count('id', filter=Q(status='sent')),
            failed=Count('id', filter=Q(status='failed')),
            pending=Count('id', filter=Q(status='pending'))
        )
        
        return Response(stats, status=status.HTTP_200_OK)
    
    @swagger_auto_schema(
        method='post',
        responses={
            200: openapi.Response(
                description="Notificação reenviada com sucesso",
                schema=NotificationSerializer
            ),
            404: 'Notificação não encontrada'
        },
        operation_description="Tenta reenviar uma notificação que falhou"
    )
    @action(detail=True, methods=['post'])
    def resend(self, request, pk=None):
        """
        Tenta reenviar uma notificação existente.
        """
        notification = self.get_object()
        
        email_service = self.notification_service.email_service
        result = email_service.send_email(
            recipient_email=notification.recipient_email,
            subject=notification.subject,
            message=notification.message,
            sender_name=notification.sender_name,
            sender_email=notification.sender_email
        )
        
        if result.get('success'):
            notification.mark_as_sent(api_response=result)
            return Response(
                {
                    'success': True,
                    'message': 'Notificação reenviada com sucesso',
                    'data': NotificationSerializer(notification).data
                },
                status=status.HTTP_200_OK
            )
        else:
            error_msg = result.get('error', 'Erro desconhecido')
            notification.mark_as_failed(error_message=error_msg)
            return Response(
                {
                    'success': False,
                    'message': 'Falha ao reenviar notificação',
                    'error': error_msg,
                    'data': NotificationSerializer(notification).data
                },
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
    def list(self, request, *args, **kwargs):
        """
        Lista todas as notificações com filtros opcionais.
        """
        queryset = self.filter_queryset(self.get_queryset())
        
        status_filter = request.query_params.get('status')
        if status_filter:
            queryset = queryset.filter(status=status_filter)
        
        email_filter = request.query_params.get('email')
        if email_filter:
            queryset = queryset.filter(recipient_email__icontains=email_filter)
        
        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)

