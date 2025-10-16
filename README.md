# 🚀 NotifySystem - Sistema de Notificações por Email

**Projeto Django Rest Framework para envio de notificações por email via API Brevo**

---

## 📋 Índice

1. [Instalação e Configuração](#instalação-e-configuração)
2. [Configuração do .env](#configuração-do-env)
3. [Como Iniciar o Projeto](#como-iniciar-o-projeto)
4. [Como Testar](#como-testar)
5. [Estrutura do Projeto](#estrutura-do-projeto)
6. [Endpoints da API](#endpoints-da-api)
7. [Troubleshooting](#troubleshooting)

---

## 📦 Instalação e Configuração

### 1. Pré-requisitos
- Python 3.8 ou superior
- pip (gerenciador de pacotes Python)

### 2. Criar Ambiente Virtual

**Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

**Linux/Mac:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Instalar Dependências

```bash
pip install -r requirements.txt
```

As seguintes bibliotecas serão instaladas:
- Django 4.2.7
- Django Rest Framework 3.14.0
- python-decouple 3.8
- requests 2.31.0
- django-cors-headers 4.3.1
- drf-yasg 1.21.7

### 4. Configurar Banco de Dados

```bash
python manage.py makemigrations
python manage.py migrate
```

### 5. (Opcional) Criar Superusuário

Para acessar o admin panel:

```bash
python manage.py createsuperuser
```

---

## ⚙️ Configuração do .env

### **IMPORTANTE: Este é o passo mais crítico!**

O projeto precisa de um arquivo `.env` na raiz com as seguintes configurações:

### Arquivo `.env` (crie este arquivo):

```env
# ===================================================================
# Configuração do NotifySystem
# ===================================================================

# Django Configuration
SECRET_KEY=django-insecure-dev-key-change-in-production-12345678
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

# Brevo Email API Configuration
EMAIL_API_URL=https://api.brevo.com/v3/smtp/email
EMAIL_API_KEY=sua-api-key-do-brevo-aqui

# Email Sender (remetente padrão - DEVE estar verificado no Brevo)
EMAIL_SENDER_NAME=NotifySystem
EMAIL_SENDER_EMAIL=seu-email-verificado@gmail.com
```

### Como Obter as Credenciais do Brevo:

1. **Criar conta no Brevo (gratuito):**
   - Acesse: https://www.brevo.com/
   - Crie uma conta gratuita

2. **Obter API Key:**
   - Faça login no Brevo
   - Vá em: **Settings → API Keys**
   - Clique em **"Create a new API key"**
   - Copie a chave gerada
   - Cole em `EMAIL_API_KEY` no arquivo `.env`

3. **Verificar Email Remetente:**
   - No Brevo, vá em: **Settings → Senders & IP**
   - Clique em **"Add a sender"**
   - Adicione seu email (ex: seuemail@gmail.com)
   - O Brevo enviará um email de confirmação
   - Confirme seu email
   - Use este email em `EMAIL_SENDER_EMAIL` no `.env`

### ⚠️ Importante:
- O arquivo `.env` está no `.gitignore` (não vai pro Git)
- NUNCA compartilhe sua API Key publicamente
- O email em `EMAIL_SENDER_EMAIL` DEVE estar verificado no Brevo
- Sem isso, os emails não serão enviados!

---

## 🚀 Como Iniciar o Projeto

### Iniciar o Servidor Django:

```bash
python manage.py runserver
```

**Saída esperada:**
```
Watching for file changes with StatReloader
Performing system checks...

System check identified no issues (0 silenced).
Django version 4.2.7, using settings 'notifysystem.settings'
Starting development server at http://127.0.0.1:8000/
Quit the server with CTRL-BREAK.
```

### URLs Disponíveis:

- **API:** http://localhost:8000/api/notifications/
- **Swagger:** http://localhost:8000/swagger/
- **ReDoc:** http://localhost:8000/redoc/
- **Admin:** http://localhost:8000/admin/

---

## 🧪 Como Testar

Existem **2 formas principais** de testar o sistema:

---

### **Opção 1: Via Swagger (RECOMENDADO)** ⭐

**Mais fácil e visual!**

#### Passo a Passo:

1. **Inicie o servidor:**
   ```bash
   python manage.py runserver
   ```

2. **Acesse o Swagger:**
   ```
   http://localhost:8000/swagger/
   ```

3. **Encontre o endpoint:**
   - Procure por: **`POST /api/notifications/send/`**
   - Clique para expandir

4. **Clique em "Try it out"**

5. **Preencha o JSON com apenas 3 campos:**
   ```json
   {
     "recipient_email": "seu-email@gmail.com",
     "subject": "Teste do Sistema",
     "message": "Se você receber este email, o sistema está funcionando!"
   }
   ```

6. **Clique em "Execute"**

7. **Veja a resposta:**
   ```json
   {
     "success": true,
     "message": "Notificação enviada com sucesso",
     "data": {
       "id": 1,
       "recipient_email": "seu-email@gmail.com",
       "subject": "Teste do Sistema",
       "status": "sent",
       ...
     }
   }
   ```

8. **Verifique seu email!**
   - Caixa de entrada
   - Pasta SPAM (mais provável na primeira vez)
   - Aba Promoções (se Gmail)

#### Campos do Swagger:

| Campo | O Que É | Obrigatório |
|-------|---------|-------------|
| **recipient_email** | Email de quem vai RECEBER | ✅ SIM |
| **subject** | Assunto do email | ✅ SIM |
| **message** | Corpo da mensagem | ✅ SIM |

**O remetente é configurado automaticamente do arquivo `.env`**

---

### **Opção 2: Via Comando Python**

**Perfeito para testes rápidos sem o servidor rodando!**

#### Comando:

```bash
python manage.py testar_email destinatario@email.com
```

#### Exemplos:

**Teste básico:**
```bash
python manage.py testar_email seu-email@gmail.com
```

**Com assunto customizado:**
```bash
python manage.py testar_email seu-email@gmail.com --assunto "Meu teste"
```

**Com mensagem customizada:**
```bash
python manage.py testar_email seu-email@gmail.com --mensagem "Minha mensagem de teste"
```

**Com tudo customizado:**
```bash
python manage.py testar_email seu-email@gmail.com \
  --assunto "Teste Completo" \
  --mensagem "Esta é uma mensagem personalizada"
```

#### Saída esperada:

```
============================================================
TESTE DE ENVIO DE EMAIL
============================================================

Destinatário: seu-email@gmail.com
Assunto: Teste NotifySystem

Enviando email...

============================================================

✓ EMAIL ENVIADO COM SUCESSO!

ID da notificação: 5
Status: sent

Verifique o email em: seu-email@gmail.com

============================================================

ESTATÍSTICAS:
  Total: 5 | Enviados: 5 | Falhas: 0
============================================================
```

---

## 🔌 Endpoints da API

### 1. **Enviar Notificação** (Principal)

**POST** `/api/notifications/send/`

Envia um email e salva no banco de dados.

**Request:**
```json
{
  "recipient_email": "destino@email.com",
  "subject": "Assunto",
  "message": "Sua mensagem"
}
```

**Response (201 - Sucesso):**
```json
{
  "success": true,
  "message": "Notificação enviada com sucesso",
  "data": {
    "id": 1,
    "recipient_email": "destino@email.com",
    "subject": "Assunto",
    "message": "Sua mensagem",
    "status": "sent",
    "created_at": "2024-10-16T12:00:00Z",
    "sent_at": "2024-10-16T12:00:01Z"
  }
}
```

---

### 2. **Listar Notificações**

**GET** `/api/notifications/`

Lista todas as notificações enviadas.

**Filtros opcionais:**
- `?status=sent` - Por status (sent, failed, pending)
- `?email=usuario@email.com` - Por email
- `?page=2` - Paginação

---

### 3. **Detalhes de uma Notificação**

**GET** `/api/notifications/{id}/`

Retorna detalhes de uma notificação específica.

---

### 4. **Estatísticas**

**GET** `/api/notifications/stats/`

Retorna estatísticas do sistema.

**Response:**
```json
{
  "total": 100,
  "sent": 85,
  "failed": 10,
  "pending": 5
}
```

---

### 5. **Reenviar Notificação**

**POST** `/api/notifications/{id}/resend/`

Tenta reenviar uma notificação que falhou.

---

### ❌ Email não está chegando

**Possíveis causas e soluções:**

1. **Verifique a pasta SPAM**
   - Emails de teste quase sempre vão para spam
   - Marque como "Não é spam"

2. **Email remetente não verificado**
   - Acesse: https://app.brevo.com/
   - Vá em: Settings → Senders & IP
   - Verifique se seu email está listado e verificado
   - Se não estiver, adicione e confirme

3. **API Key incorreta**
   - Verifique se a `EMAIL_API_KEY` no `.env` está correta
   - Gere uma nova no Brevo se necessário

4. **Arquivo .env não encontrado**
   - Certifique-se que o arquivo `.env` existe na raiz do projeto
   - Copie de `.env-exemple` se necessário

5. **Aguarde alguns minutos**
   - Emails podem demorar até 5 minutos para chegar
   - Verifique também a aba "Promoções" (Gmail)

---
