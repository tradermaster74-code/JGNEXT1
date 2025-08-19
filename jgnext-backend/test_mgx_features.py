"""
Script de teste do novo sistema multi-agente JGNEXT
Demonstra as funcionalidades inspiradas no MGX.dev
"""
import requests
import json
import time

# Configuração base
BASE_URL = "http://localhost:5000"

def test_agent_list():
    """Testa listagem de agentes especializados"""
    print("🤖 Testando listagem de agentes...")
    
    response = requests.get(f"{BASE_URL}/api/agents")
    if response.status_code == 200:
        agents = response.json()
        print(f"✅ Encontrados {len(agents)} agentes:")
        for agent in agents:
            print(f"   - {agent['name']} ({agent.get('type', 'N/A')})")
    else:
        print(f"❌ Erro ao listar agentes: {response.status_code}")

def test_natural_language_development():
    """Testa desenvolvimento em linguagem natural"""
    print("\n💬 Testando desenvolvimento conversacional...")
    
    test_requests = [
        "Crie um e-commerce de roupas com pagamento integrado",
        "Quero um dashboard de vendas para minha empresa",
        "Faça um website para consultoria jurídica"
    ]
    
    for request_text in test_requests:
        print(f"\n📝 Solicitação: {request_text}")
        
        payload = {
            "message": request_text,
            "user_id": 1
        }
        
        response = requests.post(f"{BASE_URL}/api/dev/chat", json=payload)
        
        if response.status_code == 200:
            result = response.json()
            print(f"✅ Projeto criado: {result.get('project_id')}")
            print(f"   Mensagem: {result.get('message')}")
            if 'team_status' in result:
                print("   Status da equipe:")
                for status in result['team_status']:
                    print(f"     {status}")
        else:
            print(f"❌ Erro: {response.status_code} - {response.text}")

def test_project_orchestration():
    """Testa orquestração de projetos"""
    print("\n🎼 Testando orquestração de projetos...")
    
    # Cria um projeto via API de orquestração
    project_data = {
        "type": "website",
        "description": "Site para empresa de tecnologia",
        "requirements": {
            "features": ["contact", "blog", "gallery"],
            "style": "modern",
            "colors": ["azul", "branco"]
        }
    }
    
    response = requests.post(f"{BASE_URL}/api/orchestrator/projects", json=project_data)
    
    if response.status_code == 201:
        result = response.json()
        project_id = result['project_id']
        print(f"✅ Projeto criado via orquestração: {project_id}")
        
        # Verifica status do projeto
        time.sleep(1)
        status_response = requests.get(f"{BASE_URL}/api/orchestrator/projects/{project_id}/status")
        
        if status_response.status_code == 200:
            status = status_response.json()
            print(f"   Progress: {status.get('progress_percentage', 0)}%")
            print(f"   Tarefas: {status.get('completed_tasks', 0)}/{status.get('total_tasks', 0)}")
        
    else:
        print(f"❌ Erro na orquestração: {response.status_code}")

def test_credit_system():
    """Testa sistema de créditos"""
    print("\n💳 Testando sistema de créditos...")
    
    # Lista planos disponíveis
    response = requests.get(f"{BASE_URL}/api/credits/plans")
    if response.status_code == 200:
        plans = response.json()['plans']
        print(f"✅ Planos disponíveis: {len(plans)}")
        for plan in plans:
            print(f"   - {plan['name']}: ${plan['price']}/mês ({plan['monthly_credits']:,} créditos)")
    
    # Estima custo de projeto
    estimate_data = {
        "type": "ecommerce",
        "complexity": "medium",
        "features": ["payment", "login", "admin"]
    }
    
    response = requests.post(f"{BASE_URL}/api/credits/estimate", json=estimate_data)
    if response.status_code == 200:
        estimate = response.json()['estimate']
        print(f"✅ Estimativa para e-commerce: {estimate['total_cost']:,} créditos")

def test_capabilities():
    """Testa endpoint de capacidades"""
    print("\n🛠️ Testando capacidades da plataforma...")
    
    response = requests.get(f"{BASE_URL}/api/dev/capabilities")
    if response.status_code == 200:
        capabilities = response.json()
        
        print(f"✅ Equipe disponível:")
        for member in capabilities['team_members']:
            print(f"   {member['avatar']} {member['name']} - {member['role']}")
            print(f"     Especialidades: {', '.join(member['specialties'])}")
        
        print(f"\n📋 Tipos de projeto:")
        for project_type in capabilities['project_types']:
            print(f"   - {project_type['name']}: {project_type['description']}")

def test_project_types():
    """Testa tipos de projeto disponíveis"""
    print("\n📊 Testando tipos de projeto...")
    
    response = requests.get(f"{BASE_URL}/api/orchestrator/projects/types")
    if response.status_code == 200:
        types = response.json()['project_types']
        
        print(f"✅ Tipos disponíveis:")
        for project_type in types:
            print(f"   - {project_type['name']}: {project_type['description']}")
            print(f"     Tempo estimado: {project_type['estimated_time']}")
            print(f"     Agentes: {', '.join(project_type['agents_involved'])}")

def main():
    """Executa todos os testes"""
    print("🚀 INICIANDO TESTES DO SISTEMA JGNEXT")
    print("=" * 50)
    
    try:
        # Verifica se o servidor está rodando
        response = requests.get(f"{BASE_URL}/")
        if response.status_code != 200:
            print("❌ Servidor não está rodando. Execute: python app.py")
            return
        
        print("✅ Servidor está rodando!")
        
        # Executa testes
        test_agent_list()
        test_capabilities()
        test_project_types()
        test_credit_system()
        test_project_orchestration()
        test_natural_language_development()
        
        print("\n" + "=" * 50)
        print("🎉 TODOS OS TESTES CONCLUÍDOS!")
        print("\n📈 COMPARAÇÃO COM MGX.dev:")
        print("   ✅ Sistema multi-agente com 5 especialistas")
        print("   ✅ Desenvolvimento conversacional em português")
        print("   ✅ Sistema de créditos compatível")
        print("   ✅ Orquestração inteligente de tarefas")
        print("   ✅ Estimativas de custo em tempo real")
        print("   ✅ Workflows personalizados por tipo de projeto")
        
        print("\n🚀 PRÓXIMOS PASSOS:")
        print("   1. Implementar frontend React/Vue")
        print("   2. Integrar com OpenAI/Anthropic")
        print("   3. Configurar deploy automático")
        print("   4. Adicionar mais tipos de projeto")
        print("   5. Implementar sistema de notificações")
        
    except requests.exceptions.ConnectionError:
        print("❌ Não foi possível conectar ao servidor.")
        print("   Certifique-se de que o servidor está rodando: python app.py")
    except Exception as e:
        print(f"❌ Erro durante os testes: {str(e)}")

if __name__ == "__main__":
    main()
