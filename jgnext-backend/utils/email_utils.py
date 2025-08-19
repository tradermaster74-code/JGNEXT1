
import smtplib
import ssl
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import os
from dotenv import load_dotenv

load_dotenv()

# Configuração dos servidores SMTP
SMTP_CONFIG = {
    'zoho': {
        'host': 'smtp.zoho.com',
        'port': 465,
        'use_ssl': True
    },
    'hostinger': {
        'host': 'smtp.hostinger.com',
        'port': 465,
        'use_ssl': True
    }
}

# Mapeamento de e-mails para provedores
AGENT_EMAIL_PROVIDER = {
    'luna.salles@jgnext.com': 'zoho',
    'diego.martins@jgnext.com': 'zoho',
    'valen.torres@jgnext.com': 'zoho',
    'iris.mendel@jgnext.com': 'zoho',
    'humberto@jgnext.com': 'zoho',
    'gabriel.silva@jgnext.com': 'hostinger',
    'contato@jgnext.com': 'hostinger',
}

# Função para obter usuário e senha do .env
AGENT_EMAIL_ENV = {
    'luna.salles@jgnext.com': (os.getenv('LUNA_EMAIL'), os.getenv('LUNA_PASSWORD')),
    'diego.martins@jgnext.com': (os.getenv('DIEGO_EMAIL'), os.getenv('DIEGO_PASSWORD')),
    'valen.torres@jgnext.com': (os.getenv('VALEN_EMAIL'), os.getenv('VALEN_PASSWORD')),
    'iris.mendel@jgnext.com': (os.getenv('IRIS_EMAIL'), os.getenv('IRIS_PASSWORD')),
    'humberto@jgnext.com': (os.getenv('HUMBERTO_EMAIL'), os.getenv('HUMBERTO_PASSWORD')),
    'gabriel.silva@jgnext.com': (os.getenv('GABRIEL_EMAIL'), os.getenv('GABRIEL_PASSWORD')),
    'contato@jgnext.com': (os.getenv('CONTATO_EMAIL'), os.getenv('CONTATO_PASSWORD')),
}

def send_agent_email(agent_email, to_email, subject, body):
    provider = AGENT_EMAIL_PROVIDER.get(agent_email)
    if not provider:
        raise Exception('Provedor de e-mail não configurado para este agente.')
    smtp_conf = SMTP_CONFIG[provider]
    user, password = AGENT_EMAIL_ENV[agent_email]
    if not user or not password:
        raise Exception('Usuário ou senha de e-mail não configurados.')

    msg = MIMEMultipart()
    msg['From'] = user
    msg['To'] = to_email
    msg['Subject'] = subject
    msg.attach(MIMEText(body, 'html'))

    context = ssl.create_default_context()
    with smtplib.SMTP_SSL(smtp_conf['host'], smtp_conf['port'], context=context) as server:
        server.login(user, password)
        server.sendmail(user, to_email, msg.as_string())
    return True
