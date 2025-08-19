#!/usr/bin/env python3
"""
Script para simular atividade de clientes para o Cockpit Dashboard
"""

import sqlite3
import random
import time
from datetime import datetime

# Configuração do banco de dados
DATABASE = 'cockpit_monitoring.db'

def atualizar_cliente(cliente_id, nome, plano, status):
    """Atualiza ou insere um cliente no banco de dados"""
    try:
        conn = sqlite3.connect(DATABASE)
        cursor = conn.cursor()
        
        # Verifica se o cliente já existe
        cursor.execute('SELECT id FROM clients WHERE id = ?', (cliente_id,))
        resultado = cursor.fetchone()
        
        # Formatação da timestamp como string no formato SQL
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        # Gera um valor aleatório para os créditos
        creditos = random.randint(50, 10000)
        
        if resultado:
            # Atualiza o cliente existente
            cursor.execute('''
                UPDATE clients 
                SET name = ?, status = ?, plan = ?, credits = ?, last_access = ?
                WHERE id = ?
            ''', (nome, status, plano, creditos, timestamp, cliente_id))
        else:
            # Insere um novo cliente
            cursor.execute('''
                INSERT INTO clients (id, name, status, plan, credits, last_access)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (cliente_id, nome, status, plano, creditos, timestamp))
        
        conn.commit()
        conn.close()
        print(f"[OK] Cliente atualizado: {nome} (Plano: {plano}, Créditos: {creditos})")
        return True
    except Exception as e:
        print(f"[ERRO] Erro ao atualizar cliente: {e}")
        return False

def main():
    """Função principal"""
    print(">>> Simulando atividade de clientes para o Cockpit")
    
    # Lista de clientes
    clientes = [
        {"id": 1001, "nome": "Empresa ABC Ltda", "plano": "Enterprise", "status": "active"},
        {"id": 1002, "nome": "Startup XYZ", "plano": "Pro", "status": "active"},
        {"id": 1003, "nome": "Consultoria 123", "plano": "Basic", "status": "pending"},
        {"id": 1004, "nome": "Indústrias Silva", "plano": "Enterprise", "status": "active"},
        {"id": 1005, "nome": "Tech Solutions", "plano": "Pro", "status": "inactive"},
        {"id": 1006, "nome": "Comércio Rápido", "plano": "Basic", "status": "active"},
        {"id": 1007, "nome": "Gestão Inteligente", "plano": "Enterprise", "status": "pending"},
        {"id": 1008, "nome": "Análise & Dados", "plano": "Pro", "status": "active"}
    ]
    
    # Estatísticas
    atualizados = 0
    falhas = 0
    
    # Seleciona aleatoriamente alguns clientes para atualizar (entre 3 e 6)
    clientes_selecionados = random.sample(clientes, k=random.randint(3, 6))
    
    # Atualiza os clientes
    for cliente in clientes_selecionados:
        # Chance aleatória de alterar o status
        if random.random() > 0.8:
            estados = ["active", "inactive", "pending"]
            cliente["status"] = random.choice(estados)
            
        # Chance aleatória de alterar o plano
        if random.random() > 0.9:
            planos = ["Basic", "Pro", "Enterprise"]
            cliente["plano"] = random.choice(planos)
        
        sucesso = atualizar_cliente(
            cliente["id"], 
            cliente["nome"], 
            cliente["plano"], 
            cliente["status"]
        )
        
        if sucesso:
            atualizados += 1
        else:
            falhas += 1
        
        time.sleep(0.5)
    
    print(f"\n[OK] Atividade de clientes simulada com sucesso! ({atualizados} clientes atualizados)")
    if falhas > 0:
        print(f"[AVISO] {falhas} falhas ocorreram durante o processo.")
    
    print("[INFO] Acesse http://localhost:5000 para visualizar as atividades dos clientes.")
    print("[INFO] Para simular mais atividades, execute este script novamente.")

if __name__ == "__main__":
    main()
