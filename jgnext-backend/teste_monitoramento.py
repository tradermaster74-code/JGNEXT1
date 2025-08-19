#!/usr/bin/env python3
"""
Script para testar o sistema de monitoramento do cockpit.
Insere diferentes tipos de alertas para demonstrar o sistema.
"""

import sqlite3
import time
import random
from datetime import datetime

DATABASE_PATH = 'cockpit_monitoring.db'

def criar_alerta_teste(nivel, mensagem):
    """Insere um alerta de teste no banco de dados"""
    try:
        conn = sqlite3.connect(DATABASE_PATH)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO alerts (level, message, dismissed)
            VALUES (?, ?, ?)
        ''', (nivel, mensagem, False))
        
        conn.commit()
        conn.close()
        print(f"✅ Alerta criado: {mensagem}")
    except Exception as e:
        print(f"❌ Erro ao criar alerta: {e}")

def main():
    """Função principal"""
    print("🚀 Iniciando teste do sistema de monitoramento...")
    
    # Lista de mensagens de alerta por tipo
    alertas_info = [
        "Novo cliente registrado: Empresa ABC",
        "Atualização do sistema agendada para 22/08/2025",
        "Backup automático concluído com sucesso",
        "Integração com sistema externo ativada",
        "5 novos usuários registrados nas últimas 24 horas"
    ]
    
    alertas_warning = [
        "Uso de CPU acima de 80% por mais de 10 minutos",
        "Espaço em disco abaixo de 20% no servidor principal",
        "Tentativas repetidas de login para usuário admin",
        "Renovação de licença necessária em 15 dias",
        "Taxa de erros 404 acima do normal nas últimas 2 horas"
    ]
    
    alertas_danger = [
        "CRÍTICO: Serviço de API indisponível há 5 minutos",
        "ALERTA: Detecção de possível ataque de segurança",
        "EMERGÊNCIA: Banco de dados principal não responde",
        "URGENTE: Falha na conexão com gateway de pagamento",
        "CRÍTICO: Erro de sincronização no cluster principal"
    ]
    
    # Criar alguns alertas de cada tipo
    print("\n📢 Criando alertas informativos...")
    for i in range(2):
        criar_alerta_teste("info", random.choice(alertas_info))
        time.sleep(1)
    
    print("\n⚠️ Criando alertas de aviso...")
    for i in range(2):
        criar_alerta_teste("warning", random.choice(alertas_warning))
        time.sleep(1)
    
    print("\n🚨 Criando alertas críticos...")
    for i in range(1):
        criar_alerta_teste("danger", random.choice(alertas_danger))
        time.sleep(1)
    
    print("\n✅ Teste concluído! Verifique o painel de alertas no cockpit.")
    print("🌐 Acesse http://localhost:5000 para visualizar os alertas.")

if __name__ == "__main__":
    main()
