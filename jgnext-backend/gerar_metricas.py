#!/usr/bin/env python3
"""
Script para gerar métricas de sistema simuladas para o Cockpit Dashboard
"""

import sqlite3
import random
import time
from datetime import datetime

# Configuração do banco de dados
DATABASE = 'cockpit_monitoring.db'

def criar_metrica_sistema(cpu_uso, memoria_uso, disco_uso, rede_entrada, rede_saida):
    """Insere uma métrica de sistema no banco de dados"""
    try:
        conn = sqlite3.connect(DATABASE)
        cursor = conn.cursor()
        
        # Formatação da timestamp como string no formato SQL
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        cursor.execute('''
            INSERT INTO system_metrics (timestamp, cpu_usage, memory_usage, disk_usage, network_in, network_out)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (timestamp, cpu_uso, memoria_uso, disco_uso, rede_entrada, rede_saida))
        
        conn.commit()
        metrica_id = cursor.lastrowid
        conn.close()
        print(f"[OK] Métrica criada: CPU: {cpu_uso}%, Memória: {memoria_uso}% (ID: {metrica_id})")
        return metrica_id
    except Exception as e:
        print(f"[ERRO] Erro ao criar métrica: {e}")
        return None

def gerar_dados_simulados():
    """Gera dados simulados de métricas do sistema"""
    # Valores base
    base_cpu = 30
    base_memoria = 45
    base_disco = 65
    base_rede_entrada = 5
    base_rede_saida = 3
    
    # Adicionar variação aleatória
    cpu_uso = max(min(base_cpu + random.uniform(-10, 30), 100), 0)
    memoria_uso = max(min(base_memoria + random.uniform(-10, 25), 100), 0)
    disco_uso = max(min(base_disco + random.uniform(-5, 5), 100), 0)
    rede_entrada = max(base_rede_entrada + random.uniform(-2, 10), 0)
    rede_saida = max(base_rede_saida + random.uniform(-1, 8), 0)
    
    return {
        'cpu': round(cpu_uso, 1),
        'memoria': round(memoria_uso, 1),
        'disco': round(disco_uso, 1),
        'rede_entrada': round(rede_entrada, 2),
        'rede_saida': round(rede_saida, 2)
    }

def main():
    """Função principal"""
    print(">>> Gerando métricas de sistema para o Cockpit")
    
    try:
        # Gera e registra métricas no banco de dados
        for i in range(5):  # Gera 5 métricas com alguns segundos de intervalo
            print(f"\n[INFO] Gerando métrica {i+1} de 5...")
            dados = gerar_dados_simulados()
            
            criar_metrica_sistema(
                dados['cpu'], 
                dados['memoria'], 
                dados['disco'],
                dados['rede_entrada'],
                dados['rede_saida']
            )
            
            # Pequeno intervalo para simular coleta de dados periódica
            if i < 4:  # Não espera após a última métrica
                time.sleep(2)
        
        print("\n[OK] Métricas de teste criadas com sucesso!")
        print("[INFO] Acesse http://localhost:5000 para visualizar as métricas.")
        print("[INFO] Para adicionar mais métricas, execute este script novamente.")
        
    except Exception as e:
        print(f"[ERRO] Erro ao executar script: {e}")

if __name__ == "__main__":
    main()
