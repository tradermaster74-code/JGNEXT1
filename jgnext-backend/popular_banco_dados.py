#!/usr/bin/env python3
"""
Script para popular o banco de dados do Cockpit Dashboard com dados de teste
"""

import os
import time
import subprocess
import sys

def run_script(script_name, description):
    """Executa um script Python e exibe o resultado"""
    print(f"\n{'='*60}")
    print(f">>> {description}...")
    print(f"{'='*60}")
    
    try:
        # Executa o script
        result = subprocess.run(
            [sys.executable, script_name],
            capture_output=True,
            text=True
        )
        
        # Mostra a saída
        print(result.stdout)
        
        # Se houver erro, mostra também
        if result.stderr:
            print(f"[AVISO] Erros durante a execução:")
            print(result.stderr)
            
        return result.returncode == 0
    except Exception as e:
        print(f"[ERRO] Erro ao executar {script_name}: {e}")
        return False

def main():
    """Função principal"""
    print(">>> Iniciando população do banco de dados do Cockpit Dashboard")
    print("[INFO] Este script irá gerar dados simulados para todas as tabelas")
    
    # Lista de scripts para executar
    scripts = [
        {"arquivo": "gerar_alertas.py", "descricao": "Gerando alertas de teste"},
        {"arquivo": "gerar_metricas.py", "descricao": "Gerando métricas de sistema"},
        {"arquivo": "simular_agentes.py", "descricao": "Simulando atividade de agentes"},
        {"arquivo": "simular_clientes.py", "descricao": "Simulando atividade de clientes"},
        {"arquivo": "simular_uso_ia.py", "descricao": "Simulando uso de serviços de IA"}
    ]
    
    sucessos = 0
    falhas = 0
    
    # Executa cada script
    for script in scripts:
        if run_script(script["arquivo"], script["descricao"]):
            sucessos += 1
        else:
            falhas += 1
        
        # Pequeno intervalo entre scripts
        time.sleep(1)
    
    print("\n" + "="*60)
    print(f"[OK] População de dados concluída! {sucessos} scripts executados com sucesso.")
    if falhas > 0:
        print(f"[AVISO] {falhas} scripts falharam durante a execução.")
    
    print("\n[INFO] Acesse http://localhost:5000 para visualizar o dashboard com os dados gerados.")
    print("[INFO] Execute este script novamente a qualquer momento para gerar mais dados.")
    print("="*60)

if __name__ == "__main__":
    main()
