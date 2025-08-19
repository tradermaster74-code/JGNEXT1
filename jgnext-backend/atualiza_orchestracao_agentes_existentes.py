#!/usr/bin/env python3
"""
Script para atualizar o sistema de orquestração MGX para usar os agentes existentes
(Luna, Diego, Valen, Iris, Humberto, Gabriel) em vez dos agentes criados na migração.
"""

import sqlite3
import json
import os
from datetime import datetime

def update_orchestrator_to_existing_agents():
    """Atualiza o sistema de orquestração para usar agentes existentes"""
    
    db_path = "instance/jgnext.db"
    
    if not os.path.exists(db_path):
        print(f"❌ Base de dados não encontrada em {db_path}")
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
        
        print(f"✅ Encontrados {len(existing_agents)} agentes existentes")
        
        # 3. Atualizar ProjectWorkflow para usar agentes existentes
        cursor.execute("SELECT id, assigned_agents FROM project_workflows")
        workflows = cursor.fetchall()
        
        updated_workflows = 0
        for workflow_id, assigned_agents_json in workflows:
            if assigned_agents_json:
                try:
                    assigned_agents = json.loads(assigned_agents_json)
                    
                    # Mapear agentes MGX para agentes existentes
                    new_assigned_agents = []
                    for agent in assigned_agents:
                        if agent == "Mike - Líder da Equipe":
                            new_assigned_agents.append("Diego Martins")  # Líder de operações
                        elif agent == "Emma - Gerente de Produto":
                            new_assigned_agents.append("Valen Torres")   # Estratégia e inovação
                        elif agent == "Bob - Arquiteto de Sistema":
                            new_assigned_agents.append("Gabriel Silva")  # Integração técnica
                        elif agent == "Alex - Engenheiro de Software":
                            new_assigned_agents.append("Gabriel Silva")  # Desenvolvimento
                        elif agent == "David - Analista de Dados":
                            new_assigned_agents.append("Valen Torres")   # Análise e estratégia
                        else:
                            # Se for um agente existente, manter
                            if agent in agent_ids_map:
                                new_assigned_agents.append(agent)
                    
                    # Remover duplicatas
                    new_assigned_agents = list(set(new_assigned_agents))
                    
                    cursor.execute(
                        "UPDATE project_workflows SET assigned_agents = ? WHERE id = ?",
                        (json.dumps(new_assigned_agents), workflow_id)
                    )
                    updated_workflows += 1
                    
                except json.JSONDecodeError:
                    print(f"⚠️  Erro ao processar assigned_agents para workflow {workflow_id}")
        
        print(f"✅ Atualizados {updated_workflows} workflows")
        
        # 4. Atualizar agent_collaborations para usar agentes existentes
        cursor.execute("SELECT id, agent_id, collaborator_id FROM agent_collaborations")
        collaborations = cursor.fetchall()
        
        # Mapear IDs antigos para novos
        mgx_agents_to_existing = {
            "Mike - Líder da Equipe": "Diego Martins",
            "Emma - Gerente de Produto": "Valen Torres", 
            "Bob - Arquiteto de Sistema": "Gabriel Silva",
            "Alex - Enginheiro de Software": "Gabriel Silva",
            "David - Analista de Dados": "Valen Torres"
        }
        
        # Obter IDs dos agentes MGX para remover
        cursor.execute("SELECT id, name FROM ai_agents WHERE email LIKE '%@jgnext.com' AND name NOT IN (?, ?, ?, ?, ?, ?)",
                      ('Luna Salles', 'Diego Martins', 'Valen Torres', 'Iris Mendel', 'Humberto', 'Gabriel Silva'))
        mgx_agents = cursor.fetchall()
        mgx_agent_ids = {name: agent_id for agent_id, name in mgx_agents}
        
        updated_collaborations = 0
        for collab_id, agent_id, collaborator_id in collaborations:
            # Verificar se precisa atualizar agent_id ou collaborator_id
            new_agent_id = agent_id
            new_collaborator_id = collaborator_id
            
            # Encontrar nome do agente pelo ID
            cursor.execute("SELECT name FROM ai_agents WHERE id = ?", (agent_id,))
            agent_name = cursor.fetchone()
            
            cursor.execute("SELECT name FROM ai_agents WHERE id = ?", (collaborator_id,))
            collaborator_name = cursor.fetchone()
            
            if agent_name and agent_name[0] in mgx_agents_to_existing:
                new_agent_name = mgx_agents_to_existing[agent_name[0]]
                if new_agent_name in agent_ids_map:
                    new_agent_id = agent_ids_map[new_agent_name]
            
            if collaborator_name and collaborator_name[0] in mgx_agents_to_existing:
                new_collaborator_name = mgx_agents_to_existing[collaborator_name[0]]
                if new_collaborator_name in agent_ids_map:
                    new_collaborator_id = agent_ids_map[new_collaborator_name]
            
            if new_agent_id != agent_id or new_collaborator_id != collaborator_id:
                cursor.execute(
                    "UPDATE agent_collaborations SET agent_id = ?, collaborator_id = ? WHERE id = ?",
                    (new_agent_id, new_collaborator_id, collab_id)
                )
                updated_collaborations += 1
        
        print(f"✅ Atualizadas {updated_collaborations} colaborações")
        
        # 5. Atualizar workflow_tasks para usar agentes existentes
        cursor.execute("SELECT id, assigned_agent FROM workflow_tasks WHERE assigned_agent IS NOT NULL")
        tasks = cursor.fetchall()
        
        updated_tasks = 0
        for task_id, assigned_agent in tasks:
            if assigned_agent in mgx_agents_to_existing:
                new_agent = mgx_agents_to_existing[assigned_agent]
                cursor.execute(
                    "UPDATE workflow_tasks SET assigned_agent = ? WHERE id = ?",
                    (new_agent, task_id)
                )
                updated_tasks += 1
        
        print(f"✅ Atualizadas {updated_tasks} tarefas")
        
        # 6. Remover agentes MGX criados na migração
        mgx_agent_names = list(mgx_agents_to_existing.keys())
        if mgx_agent_names:
            placeholders = ', '.join(['?' for _ in mgx_agent_names])
            cursor.execute(f"DELETE FROM ai_agents WHERE name IN ({placeholders})", mgx_agent_names)
            deleted_agents = cursor.rowcount
            print(f"✅ Removidos {deleted_agents} agentes MGX temporários")
        
        # 7. Atualizar AgentOrchestrator para reconhecer agentes existentes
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
        
        # Criar ou atualizar configuração do orquestrador
        cursor.execute("""
            INSERT OR REPLACE INTO system_config (key, value, updated_at)
            VALUES ('orchestrator_config', ?, ?)
        """, (json.dumps(orchestrator_config), datetime.now().isoformat()))
        
        print("✅ Configuração do orquestrador atualizada")
        
        # 8. Commit das mudanças
        conn.commit()
        
        print("\n🎉 Sistema de orquestração atualizado com sucesso!")
        print("\n📋 Mapeamento final dos agentes:")
        for agent, data in existing_agents_mapping.items():
            if agent in agent_ids_map:
                print(f"   • {agent} ({data['mgx_equivalent']}) - ID: {agent_ids_map[agent]}")
        
        return True
        
    except Exception as e:
        conn.rollback()
        print(f"❌ Erro durante atualização: {str(e)}")
        return False
        
    finally:
        conn.close()

def update_orchestrator_service():
    """Atualiza o arquivo do serviço de orquestração para usar agentes existentes"""
    
    service_file = "services/agent_orchestrator.py"
    
    if not os.path.exists(service_file):
        print(f"❌ Arquivo {service_file} não encontrado")
        return False
    
    try:
        with open(service_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Atualizar mapeamento de agentes no serviço
        new_mapping = '''        # Mapeamento de agentes existentes para suas especialidades
        self.agent_specialties = {
            "Luna Salles": ["atendimento", "suporte", "relacionamento", "satisfacao", "cliente"],
            "Diego Martins": ["projetos", "operacoes", "processos", "automacao", "gestao"],
            "Valen Torres": ["inovacao", "estrategia", "tendencias", "analise", "pesquisa"],
            "Iris Mendel": ["marketing", "comunicacao", "campanhas", "conteudo", "midias"],
            "Humberto": ["administracao", "gestao", "usuarios", "compliance", "documentos"],
            "Gabriel Silva": ["integracao", "desenvolvimento", "apis", "sistemas", "tecnico"]
        }'''
        
        # Substituir o mapeamento antigo
        import re
        pattern = r'self\.agent_specialties = \{[^}]+\}'
        
        if re.search(pattern, content, re.DOTALL):
            content = re.sub(pattern, new_mapping.strip(), content, flags=re.DOTALL)
        else:
            # Se não encontrar, adicionar após o __init__
            init_pattern = r'(def __init__\(self[^:]*:\s*)'
            content = re.sub(init_pattern, r'\1\n' + new_mapping + '\n        ', content)
        
        # Salvar arquivo atualizado
        with open(service_file, 'w', encoding='utf-8') as f:
            f.write(content)
        
        print(f"✅ Arquivo {service_file} atualizado")
        return True
        
    except Exception as e:
        print(f"❌ Erro ao atualizar {service_file}: {str(e)}")
        return False

if __name__ == "__main__":
    print("🚀 Iniciando atualização do sistema de orquestração...")
    print("📌 Integrando MGX features com agentes existentes\n")
    
    # Executar atualizações
    db_success = update_orchestrator_to_existing_agents()
    service_success = update_orchestrator_service()
    
    if db_success and service_success:
        print("\n✅ Atualização concluída com sucesso!")
        print("\n🎯 Próximos passos:")
        print("   1. Reiniciar o servidor Flask")
        print("   2. Testar endpoints de orquestração")
        print("   3. Verificar integração com agentes existentes")
    else:
        print("\n❌ Algumas atualizações falharam. Verifique os logs.")
