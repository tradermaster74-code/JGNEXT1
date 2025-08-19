import sqlite3
import json
import smtplib
from email.mime.text import MIMEText

# Configurações padrão Zoho Mail
SMTP_SERVER_ZOHO = 'smtp.zoho.com'
SMTP_PORT_ZOHO = 465

# Configurações padrão Hostinger
SMTP_SERVER_HOSTINGER = 'smtp.hostinger.com'
SMTP_PORT_HOSTINGER = 465

# Lista de agentes e servidores
agents = [
    ("Humberto", SMTP_SERVER_ZOHO, SMTP_PORT_ZOHO),
    ("Diego Martins", SMTP_SERVER_ZOHO, SMTP_PORT_ZOHO),
    ("Luna Salles", SMTP_SERVER_ZOHO, SMTP_PORT_ZOHO),
    ("Iris Mendel", SMTP_SERVER_ZOHO, SMTP_PORT_ZOHO),
    ("Valen Torres", SMTP_SERVER_ZOHO, SMTP_PORT_ZOHO),
    ("Gabriel Silva", SMTP_SERVER_HOSTINGER, SMTP_PORT_HOSTINGER),
    ("Contato", SMTP_SERVER_HOSTINGER, SMTP_PORT_HOSTINGER)
]

conn = sqlite3.connect('instance/jgnext.db')
cursor = conn.cursor()

for name, smtp_server, smtp_port in agents:
    cursor.execute("SELECT config_params FROM ai_agents WHERE name = ?", (name,))
    row = cursor.fetchone()
    if row and row[0]:
        try:
            params = json.loads(row[0])
            email = params.get('email')
            senha = params.get('senha')
            if not email or not senha:
                print(f"{name}: E-mail ou senha não configurados.")
                continue
            msg = MIMEText(f"Teste de integração SMTP para o agente {name}.")
            msg['Subject'] = f"Teste SMTP - {name}"
            msg['From'] = email
            msg['To'] = email
            try:
                with smtplib.SMTP_SSL(smtp_server, smtp_port) as server:
                    server.login(email, senha)
                    server.sendmail(email, [email], msg.as_string())
                print(f"{name}: E-mail de teste enviado com sucesso.")
            except Exception as e:
                print(f"{name}: Falha ao enviar e-mail - {e}")
        except Exception as e:
            print(f"{name}: Erro ao ler config_params - {e}")
    else:
        print(f"{name}: config_params não encontrado.")

conn.close()
