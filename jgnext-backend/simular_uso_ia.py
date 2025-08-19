#!/usr/bin/env python3
"""
Script para simular o uso de serviços de IA para o Cockpit Dashboard
"""

import sqlite3
import random
import time
from datetime import datetime, timedelta

# Configuração do banco de dados
DATABASE = 'cockpit_monitoring.db'

def adicionar_uso_ia(servico, requisicoes, custo, tempo_resposta, data=None):
    """Adiciona dados de uso de IA no banco de dados"""
    try:
        conn = sqlite3.connect(DATABASE)
        cursor = conn.cursor()
        
        # Se a data não foi fornecida, usa a data atual
        if data is None:
            data = datetime.now().strftime('%Y-%m-%d')
            
        # Verifica se já existe um registro para esta data e serviço
        cursor.execute(
            'SELECT id FROM ai_usage WHERE service = ? AND date = ?', 
            (servico, data)
        )
        resultado = cursor.fetchone()
        
        if resultado:
            # Atualiza o registro existente
            cursor.execute('''
                UPDATE ai_usage 
                SET requests_count = requests_count + ?, 
                    cost = cost + ?,
                    avg_response_time = (avg_response_time + ?) / 2
                WHERE service = ? AND date = ?
            ''', (requisicoes, custo, tempo_resposta, servico, data))
        else:
            # Insere um novo registro
            cursor.execute('''
                INSERT INTO ai_usage (service, requests_count, cost, avg_response_time, date)
                VALUES (?, ?, ?, ?, ?)
            ''', (servico, requisicoes, custo, tempo_resposta, data))
        
        conn.commit()
        conn.close()
        print(f"[OK] Uso de IA registrado: {servico} ({requisicoes} requisições, ${custo:.4f})")
        return True
    except Exception as e:
        print(f"[ERRO] Erro ao registrar uso de IA: {e}")
        return False

def main():
    """Função principal"""
    print(">>> Simulando uso de serviços de IA para o Cockpit")
    
    # Lista de serviços de IA
    servicos = [
        "OpenAI GPT-4",
        "OpenAI GPT-3.5 Turbo",
        "Anthropic Claude",
        "Google Gemini Pro",
        "Groq LLaMA"
    ]
    
    # Gera dados para hoje e possivelmente para dias anteriores
    data_atual = datetime.now()
    
    # Dias para gerar dados (hoje e até 3 dias para trás)
    dias_para_gerar = random.randint(1, 4)
    
    # Para cada dia
    for i in range(dias_para_gerar):
        data = (data_atual - timedelta(days=i)).strftime('%Y-%m-%d')
        print(f"\n[DATA] Gerando dados para {data}:")
        
        # Para cada serviço, adiciona dados aleatórios
        for servico in servicos:
            # Nem todos os serviços são usados todos os dias
            if random.random() < 0.8:  # 80% de chance de o serviço ser usado no dia
                # Gera valores aleatórios para requisições, custo e tempo de resposta
                requisicoes = random.randint(10, 500)
                # Custo médio por requisição entre $0.001 e $0.02
                custo_por_req = random.uniform(0.001, 0.02)
                custo = round(requisicoes * custo_por_req, 4)
                tempo_resposta = round(random.uniform(0.5, 3.0), 2)
                
                adicionar_uso_ia(servico, requisicoes, custo, tempo_resposta, data)
                time.sleep(0.2)
    
    print("\n[OK] Dados de uso de IA simulados com sucesso!")
    print("[INFO] Acesse http://localhost:5000 para visualizar os dados de uso de IA.")
    print("[INFO] Para simular mais dados, execute este script novamente.")

if __name__ == "__main__":
    main()
