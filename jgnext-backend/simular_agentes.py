#!/usr/bin/env python3
"""
Script para simular atividade de agentes para o Cockpit Dashboard
"""

import sqlite3
import random
import time
from datetime import datetime

# Configuração do banco de dados
DATABASE = 'cockpit_monitoring.db'

def atualizar_atividade_agente(agente_id, nome, papel, status):
    """Atualiza ou insere um agente no banco de dados"""
    try:
        conn = sqlite3.connect(DATABASE)
        cursor = conn.cursor()
        
        # Verifica se o agente já existe
        cursor.execute('SELECT id FROM agents WHERE id = ?', (agente_id,))
        resultado = cursor.fetchone()
        
        # Formatação da timestamp como string no formato SQL
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        if resultado:
            # Atualiza o agente existente
            cursor.execute('''
                UPDATE agents 
                SET name = ?, role = ?, status = ?, last_activity = ?, task_count = task_count + ?
                WHERE id = ?
            ''', (nome, papel, status, timestamp, random.randint(1, 3), agente_id))
        else:
            # Insere um novo agente
            avatares = [
                "https://robohash.org/agent1?size=64x64",
                "https://robohash.org/agent2?size=64x64",
                "https://robohash.org/agent3?size=64x64",
                "https://robohash.org/agent4?size=64x64",
                "https://robohash.org/agent5?size=64x64"
            ]
            avatar = random.choice(avatares)
            
            cursor.execute('''
                INSERT INTO agents (id, name, role, status, last_activity, task_count, avatar)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (agente_id, nome, papel, status, timestamp, random.randint(1, 5), avatar))
        
        conn.commit()
        conn.close()
        print(f"[OK] Agente atualizado: {nome} ({status})")
        return True
    except Exception as e:
        print(f"[ERRO] Erro ao atualizar agente: {e}")
        return False

def main():
    """Função principal"""
    print(">>> Simulando atividade de agentes para o Cockpit")
    
    # Lista de agentes
    agentes = [
        {"id": "agent-001", "nome": "Gabriel", "papel": "Assistente Executivo", "status": "online"},
        {"id": "agent-002", "nome": "Luna", "papel": "Analista de Dados", "status": "busy"},
        {"id": "agent-003", "nome": "Diego", "papel": "Especialista Técnico", "status": "online"},
        {"id": "agent-004", "nome": "Valentina", "papel": "Gerente de Projetos", "status": "online"},
        {"id": "agent-005", "nome": "Humberto", "papel": "Consultor Financeiro", "status": "offline"}
    ]
    
    # Estatísticas
    atualizados = 0
    falhas = 0
    
    # Atualiza os agentes
    for agente in agentes:
        # Chance aleatória de alterar o status
        if random.random() > 0.7:
            estados = ["online", "busy", "offline"]
            agente["status"] = random.choice(estados)
        
        sucesso = atualizar_atividade_agente(
            agente["id"], 
            agente["nome"], 
            agente["papel"], 
            agente["status"]
        )
        
        if sucesso:
            atualizados += 1
        else:
            falhas += 1
        
        time.sleep(0.5)
    
    print(f"\n[OK] Atividade de agentes simulada com sucesso! ({atualizados} agentes atualizados)")
    if falhas > 0:
        print(f"[AVISO] {falhas} falhas ocorreram durante o processo.")
    
    print("[INFO] Acesse http://localhost:5000 para visualizar as atividades dos agentes.")
    print("[INFO] Para simular mais atividades, execute este script novamente.")

if __name__ == "__main__":
    main()
