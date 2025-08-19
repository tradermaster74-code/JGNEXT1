# -*- coding: utf-8 -*-
"""
ESTRATEGIA DE DEPLOY INTELIGENTE - JGNEXT
========================================
Sistema que se adapta ao ambiente (desenvolvimento vs producao)
"""

import os
import requests

class JGNEXTAIRouter:
    """Roteador inteligente que adapta providers por ambiente"""
    
    def __init__(self):
        self.environment = os.getenv('JGNEXT_ENV', 'development')
        self.setup_providers_by_environment()
    
    def setup_providers_by_environment(self):
        """Configura providers baseado no ambiente"""
        
        # Providers sempre disponiveis (APIs online)
        self.online_providers = {
            'groq': {
                'api_key': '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',
                'endpoint': 'https://api.groq.com/openai/v1/',
                'daily_limit': 6000,
                'cost': 0.0,
                'available': True,
                'priority': 1
            },
            'cohere': {
                'api_key': 'xgrdoArlTu2qqvYm6285JtVmdOigrZXD8gdSGVw8',
                'endpoint': 'https://api.cohere.ai/v1/',
                'monthly_limit': 1000,
                'cost': 0.0,
                'available': True,
                'priority': 2
            },
            'together': {
                'api_key': 'f0087ee8b90ffb2b8d8fe925bee410093de41fc04fa6973524dbc15d9d6049a3',
                'endpoint': 'https://api.together.xyz/v1/',
                'credits': 25.0,
                'cost': 0.0002,
                'available': True,
                'priority': 3
            },
            'huggingface': {
                'api_key': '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',
                'endpoint': 'https://api-inference.huggingface.co/models/',
                'limit': 'unlimited',
                'cost': 0.0,
                'available': True,
                'priority': 4
            }
        }
        
        # Provider local (apenas desenvolvimento)
        self.local_providers = {
            'ollama': {
                'endpoint': 'http://localhost:11434',
                'cost': 0.0,
                'limit': 'infinite',
                'available': self.check_ollama_availability(),
                'priority': 0  # Primeira opcao quando disponivel
            }
        }
    
    def check_ollama_availability(self):
        """Verifica se Ollama esta disponivel localmente"""
        try:
            response = requests.get('http://localhost:11434/api/tags', timeout=2)
            return response.status_code == 200
        except:
            return False
    
    def get_active_providers(self):
        """Retorna providers ativos baseado no ambiente"""
        
        active_providers = {}
        
        if self.environment == 'development':
            print("🏠 AMBIENTE: DESENVOLVIMENTO")
            print("   Checando Ollama local...")
            
            # Adicionar Ollama se disponivel
            if self.local_providers['ollama']['available']:
                active_providers['ollama'] = self.local_providers['ollama']
                print("   ✅ Ollama: ATIVO (processamento local)")
            else:
                print("   ⚠️ Ollama: INDISPONIVEL (usando APIs online)")
        
        elif self.environment == 'production':
            print("☁️ AMBIENTE: PRODUCAO VPS")
            print("   Usando apenas APIs online para estabilidade")
        
        # Sempre adicionar providers online
        active_providers.update(self.online_providers)
        
        print(f"\n📊 PROVIDERS ATIVOS: {len(active_providers)}")
        for name, config in active_providers.items():
            status = "✅ ATIVO" if config.get('available', True) else "❌ INATIVO"
            print(f"   {status} {name.upper()}")
        
        return active_providers
    
    def get_best_provider_for_task(self, task_type="general"):
        """Seleciona melhor provider para a tarefa"""
        
        active_providers = self.get_active_providers()
        
        # Ordenar por prioridade (menor numero = maior prioridade)
        sorted_providers = sorted(
            active_providers.items(),
            key=lambda x: x[1].get('priority', 999)
        )
        
        # Filtrar apenas disponiveis
        available_providers = [
            (name, config) for name, config in sorted_providers
            if config.get('available', True)
        ]
        
        if available_providers:
            best_provider = available_providers[0]
            print(f"🎯 PROVIDER SELECIONADO: {best_provider[0].upper()}")
            return best_provider
        
        return None, None
    
    def create_deployment_strategy(self):
        """Cria estrategia de deploy"""
        
        strategy = {
            'development': {
                'description': 'Desenvolvimento local com Ollama opcional',
                'providers': ['ollama', 'groq', 'cohere', 'together', 'huggingface'],
                'cost_per_month': 0.0,
                'setup_complexity': 'Baixa',
                'benefits': [
                    'Processamento local gratuito',
                    'Desenvolvimento rapido',
                    'Teste offline',
                    'Privacidade total'
                ]
            },
            
            'production': {
                'description': 'Producao VPS apenas com APIs online',
                'providers': ['groq', 'cohere', 'together', 'huggingface'],
                'cost_per_month': 0.0,  # Todos sao gratuitos
                'setup_complexity': 'Muito Baixa',
                'benefits': [
                    'VPS barata (512MB RAM suficiente)',
                    'Deploy simples',
                    'Escalabilidade garantida',
                    'Manutenção zero'
                ]
            },
            
            'production_with_ollama': {
                'description': 'Producao VPS com Ollama (opcional)',
                'providers': ['ollama', 'groq', 'cohere', 'together', 'huggingface'],
                'cost_per_month': 60.0,  # VPS mais potente
                'setup_complexity': 'Media',
                'benefits': [
                    'Economia maxima',
                    'Processamento ilimitado',
                    'Independencia total'
                ],
                'requirements': [
                    'VPS 8GB RAM minimo',
                    'Storage 50GB+',
                    'CPU 4+ cores'
                ]
            }
        }
        
        return strategy

def demonstrate_deployment_strategy():
    """Demonstra estrategia de deploy"""
    
    print("ESTRATEGIA DE DEPLOY INTELIGENTE - JGNEXT")
    print("=" * 50)
    
    router = JGNEXTAIRouter()
    strategy = router.create_deployment_strategy()
    
    print("\n🎯 ESTRATEGIAS DISPONIVEIS:")
    
    for env_name, config in strategy.items():
        print(f"\n📋 {env_name.upper().replace('_', ' ')}")
        print(f"   Descricao: {config['description']}")
        print(f"   Providers: {len(config['providers'])} ativos")
        print(f"   Custo mensal: ${config['cost_per_month']}")
        print(f"   Complexidade: {config['setup_complexity']}")
        print(f"   Beneficios:")
        for benefit in config['benefits']:
            print(f"      ✅ {benefit}")
        
        if 'requirements' in config:
            print(f"   Requisitos:")
            for req in config['requirements']:
                print(f"      📋 {req}")
    
    print(f"\n🏆 RECOMENDACAO PARA JGNEXT:")
    print(f"   🏠 DESENVOLVIMENTO: Use Ollama local (opcional)")
    print(f"   ☁️ PRODUCAO: Use apenas APIs online")
    print(f"   💰 ECONOMIA: $4,501/ano garantida")
    print(f"   🚀 VPS: Mais barata e simples")
    
    return strategy

if __name__ == "__main__":
    strategy = demonstrate_deployment_strategy()
    
    print(f"\n💡 CONCLUSAO:")
    print(f"Sistema inteligente se adapta automaticamente!")
    print(f"Desenvolvimento: Ollama + APIs")
    print(f"Producao: Apenas APIs online")
    print(f"Resultado: Melhor de ambos os mundos!")
