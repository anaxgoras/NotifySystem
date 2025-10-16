from rest_framework import serializers
from .models import Notification


class NotificationSerializer(serializers.ModelSerializer):
    """
    Serializer para o model Notification.
    """
    class Meta:
        model = Notification
        fields = [
            'id',
            'recipient_email',
            'subject',
            'message',
            'sender_name',
            'sender_email',
            'status',
            'created_at',
            'updated_at',
            'sent_at',
            'error_message'
        ]
        read_only_fields = ['id', 'status', 'created_at', 'updated_at', 'sent_at', 'error_message']


class SendNotificationSerializer(serializers.Serializer):

    recipient_email = serializers.EmailField(
        required=True,
        help_text='Email do destinatário (quem vai receber)'
    )
    subject = serializers.CharField(
        required=True,
        max_length=255,
        help_text='Assunto do email'
    )
    message = serializers.CharField(
        required=True,
        help_text='Corpo da mensagem do email'
    )
    
    def validate_message(self, value):
        """Valida que a mensagem não está vazia."""
        if not value or not value.strip():
            raise serializers.ValidationError("A mensagem não pode estar vazia.")
        return value.strip()
    
    def validate_subject(self, value):
        """Valida que o assunto não está vazio."""
        if not value or not value.strip():
            raise serializers.ValidationError("O assunto não pode estar vazio.")
        return value.strip()


class NotificationStatsSerializer(serializers.Serializer):
    """
    Serializer para estatísticas de notificações.
    """
    total = serializers.IntegerField()
    sent = serializers.IntegerField()
    failed = serializers.IntegerField()
    pending = serializers.IntegerField()

