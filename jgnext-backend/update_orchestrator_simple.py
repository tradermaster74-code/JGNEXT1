#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import sqlite3
import json
import os
from datetime import datetime

def update_orchestrator_to_existing_agents():
    """Atualiza o sistema de orquestracao para usar agentes existentes"""
    
    db_path = "instance/jgnext.db"
    
    if not os.path.exists(db_path):
        print(f"Base de dados nao encontrada em {db_path}")
        return False
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    try:
        print("Atualizando sistema de orquestracao para agentes existentes...")
        
        # 1. Mapeamento dos agentes existentes para MGX
        existing_agents_mapping = {
            "Luna Salles": {
                "role": "Atendimento e Relacionamento", 
                "mgx_equivalent": "Customer Success Manager",
                "specialties": ["atendimento", "suporte", "relacionamento", "satisfacao"],
                "email": "luna.salles@jgnext.com"
            },
            "Diego Martins": {
                "role": "Operacoes e Projetos",
                "mgx_equivalent": "Project Manager / Operations Lead", 
                "specialties": ["projetos", "operacoes", "processos", "automacao"],
                "email": "diego.martins@jgnext.com"
            },
            "Valen Torres": {
                "role": "Inovacao e Estrategia",
                "mgx_equivalent": "Innovation Lead / Strategic Analyst",
                "specialties": ["inovacao", "estrategia", "tendencias", "analise"],
                "email": "valen.torres@jgnext.com"
            },
            "Iris Mendel": {
                "role": "Marketing e Comunicacao",
                "mgx_equivalent": "Marketing Lead / Communications",
                "specialties": ["marketing", "comunicacao", "campanhas", "conteudo"],
                "email": "iris.mendel@jgnext.com"
            },
            "Humberto": {
                "role": "Administracao e Gestao",
                "mgx_equivalent": "Administrative Lead / Manager",
                "specialties": ["administracao", "gestao", "usuarios", "compliance"],
                "email": "humberto@jgnext.com"
            },
            "Gabriel Silva": {
                "role": "Integracao e Desenvolvimento",
                "mgx_equivalent": "Technical Lead / Integration Specialist",
                "specialties": ["integracao", "desenvolvimento", "apis", "sistemas"],
                "email": "gabriel.silva@jgnext.com"
            }
        }
        
        # 2. Obter IDs dos agentes existentes
        cursor.execute("SELECT id, name FROM ai_agents WHERE name IN (?, ?, ?, ?, ?, ?)",
                      ('Luna Salles', 'Diego Martins', 'Valen Torres', 'Iris Mendel', 'Humberto', 'Gabriel Silva'))
        
        existing_agents = cursor.fetchall()
        agent_ids_map = {name: agent_id for agent_id, name in existing_agents}
        
        print(f"Encontrados {len(existing_agents)} agentes existentes")
        
        # 3. Remover agentes MGX criados na migração
        mgx_agent_names = [
            "Mike - Lider da Equipe",
            "Emma - Gerente de Produto", 
            "Bob - Arquiteto de Sistema",
            "Alex - Engenheiro de Software",
            "David - Analista de Dados"
        ]
        
        for name in mgx_agent_names:
            cursor.execute("DELETE FROM ai_agents WHERE name = ?", (name,))
        
        deleted_agents = cursor.rowcount
        print(f"Removidos {deleted_agents} agentes MGX temporarios")
        
        # 4. Atualizar configuração do orquestrador
        orchestrator_config = {
            "agents_mapping": existing_agents_mapping,
            "default_workflows": {
                "customer_support": ["Luna Salles", "Humberto"],
                "product_development": ["Gabriel Silva", "Valen Torres", "Diego Martins"],
                "marketing_campaign": ["Iris Mendel", "Luna Salles"],
                "system_integration": ["Gabriel Silva", "Diego Martins"],
                "innovation_project": ["Valen Torres", "Diego Martins", "Gabriel Silva"],
                "administrative_task": ["Humberto", "Diego Martins"]
            },
            "agent_specialties": {
                agent: data["specialties"] 
                for agent, data in existing_agents_mapping.items()
            }
        }
        
        # Verificar se a tabela system_config existe
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS system_config (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                key TEXT UNIQUE NOT NULL,
                value TEXT,
                updated_at TEXT
            )
        """)
        
        # Inserir configuração do orquestrador
        cursor.execute("""
            INSERT OR REPLACE INTO system_config (key, value, updated_at)
            VALUES ('orchestrator_config', ?, ?)
        """, (json.dumps(orchestrator_config), datetime.now().isoformat()))
        
        print("Configuracao do orquestrador atualizada")
        
        # 5. Commit das mudanças
        conn.commit()
        
        print("\nSistema de orquestracao atualizado com sucesso!")
        print("\nMapeamento final dos agentes:")
        for agent, data in existing_agents_mapping.items():
            if agent in agent_ids_map:
                print(f"   - {agent} ({data['mgx_equivalent']}) - ID: {agent_ids_map[agent]}")
        
        return True
        
    except Exception as e:
        conn.rollback()
        print(f"Erro durante atualizacao: {str(e)}")
        return False
        
    finally:
        conn.close()

if __name__ == "__main__":
    print("Iniciando atualizacao do sistema de orquestracao...")
    print("Integrando MGX features com agentes existentes\n")
    
    success = update_orchestrator_to_existing_agents()
    
    if success:
        print("\nAtualizacao concluida com sucesso!")
        print("\nProximos passos:")
        print("   1. Reiniciar o servidor Flask")
        print("   2. Testar endpoints de orquestracao")
        print("   3. Verificar integracao com agentes existentes")
    else:
        print("\nAlgumas atualizacoes falharam. Verifique os logs.")
