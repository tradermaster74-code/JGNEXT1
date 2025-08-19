#!/usr/bin/env python3
"""
Script para gerar alertas de teste para o Cockpit Dashboard
"""

import sqlite3
import random
import time
from datetime import datetime

# Configuração do banco de dados
DATABASE = 'cockpit_monitoring.db'

def criar_alerta(nivel, mensagem):
    """Insere um alerta no banco de dados"""
    try:
        conn = sqlite3.connect(DATABASE)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO alerts (level, message, dismissed)
            VALUES (?, ?, 0)
        ''', (nivel, mensagem))
        
        conn.commit()
        alerta_id = cursor.lastrowid
        conn.close()
        print(f"[OK] Alerta criado: {mensagem} (ID: {alerta_id})")
        return alerta_id
    except Exception as e:
        print(f"[ERRO] Erro ao criar alerta: {e}")
        return None

def main():
    """Função principal"""
    print(">>> Gerando alertas de teste para o Cockpit")
    
    # Lista de mensagens de alerta por tipo
    alertas_info = [
        "Novo cliente registrado: Empresa ABC",
        "Atualização do sistema agendada para amanhã",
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
    print("\n[INFO] Criando alertas informativos...")
    for i in range(2):
        criar_alerta("info", random.choice(alertas_info))
        time.sleep(0.5)
    
    print("\n[AVISO] Criando alertas de aviso...")
    for i in range(2):
        criar_alerta("warning", random.choice(alertas_warning))
        time.sleep(0.5)
    
    print("\n[CRITICO] Criando alertas críticos...")
    for i in range(1):
        criar_alerta("danger", random.choice(alertas_danger))
        time.sleep(0.5)
    
    print("\n[OK] Alertas de teste criados com sucesso!")
    print("[INFO] Acesse http://localhost:5000 para visualizar os alertas.")
    print("[INFO] Para adicionar mais alertas, execute este script novamente.")

if __name__ == "__main__":
    main()
