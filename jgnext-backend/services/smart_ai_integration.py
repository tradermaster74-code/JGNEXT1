"""
🤖 INTEGRAÇÃO DE IAs GRATUITAS NO SISTEMA JGNEXT
===============================================

Integra múltiplas IAs gratuitas no sistema existente para maximizar lucro
"""

from services.security_vault import security_vault
import requests
import json
import time
from datetime import datetime
from typing import Dict, List, Any, Optional

class JGNEXTSmartAI:
    """Sistema inteligente de IA com otimização de custos"""
    
    def __init__(self):
        self.client_id = "JGNEXT_OFICIAL_2024"
        self.session_token = None
        
        # Configurações de IA
        self.ai_configs = {
            'free_ais': {
                'groq': {
                    'name': 'Groq',
                    'base_url': 'https://api.groq.com/openai/v1/chat/completions',
                    'models': ['llama2-70b-4096', 'mixtral-8x7b-32768', 'gemma-7b-it'],
                    'daily_limit': 6000,
                    'cost_per_request': 0.0,
                    'speed': 'ultra_fast',
                    'best_for': ['conversação', 'análise_texto', 'respostas_rápidas']
                },
                'huggingface': {
                    'name': 'Hugging Face',
                    'base_url': 'https://api-inference.huggingface.co/models',
                    'models': {
                        'sentiment': 'cardiffnlp/twitter-roberta-base-sentiment-latest',
                        'translation': 'Helsinki-NLP/opus-mt-pt-en',
                        'summarization': 'facebook/bart-large-cnn',
                        'qa': 'deepset/roberta-base-squad2'
                    },
                    'daily_limit': 1000,
                    'cost_per_request': 0.0,
                    'speed': 'fast',
                    'best_for': ['tradução', 'sentimento', 'resumos', 'qa_simples']
                },
                'together': {
                    'name': 'Together AI',
                    'base_url': 'https://api.together.xyz/inference',
                    'models': ['togethercomputer/llama-2-7b-chat', 'mistralai/Mistral-7B-Instruct-v0.1'],
                    'daily_limit': 1000,
                    'cost_per_request': 0.0,  # Usa créditos gratuitos
                    'speed': 'medium',
                    'best_for': ['desenvolvimento', 'código', 'documentação']
                },
                'ollama': {
                    'name': 'Ollama Local',
                    'base_url': 'http://localhost:11434/api/generate',
                    'models': ['llama2:7b', 'mistral:7b', 'codellama:7b'],
                    'daily_limit': 999999,  # Sem limite local
                    'cost_per_request': 0.0,
                    'speed': 'medium',
                    'best_for': ['desenvolvimento_local', 'testes', 'prototipagem']
                }
            },
            'paid_ais': {
                'claude': {
                    'cost_per_1k_tokens': 0.015,
                    'best_for': ['análise_complexa', 'código_avançado', 'documentação_técnica']
                },
                'openai': {
                    'cost_per_1k_tokens': 0.03,
                    'best_for': ['tarefas_críticas', 'arquitetura', 'estratégia']
                }
            }
        }
        
        # Contador de uso
        self.usage_stats = {
            'total_requests': 0,
            'free_requests': 0,
            'paid_requests': 0,
            'money_saved': 0.0,
            'daily_usage': {}
        }
    
    def authenticate_vault(self):
        """Autentica no cofre para acessar chaves"""
        
        if self.session_token:
            return True
        
        try:
            auth_result = security_vault.authenticate_client_vault(
                client_id=self.client_id,
                master_password="JGN3xt@M4st3rV4ult2024!S3cur3",
                ip_address="127.0.0.1"
            )
            
            if auth_result.get('success'):
                self.session_token = auth_result.get('session_token')
                return True
            else:
                print(f"❌ Erro autenticação cofre: {auth_result.get('error')}")
                return False
                
        except Exception as e:
            print(f"❌ Erro ao autenticar: {str(e)}")
            return False
    
    def get_ai_credentials(self, ai_name: str) -> Optional[Dict]:
        """Recupera credenciais de IA do cofre"""
        
        if not self.authenticate_vault():
            return None
        
        try:
            # Mapear nomes para chaves do cofre
            key_mapping = {
                'groq': 'groq_credentials',
                'huggingface': 'huggingface_credentials', 
                'together': 'together_credentials',
                'cohere': 'cohere_credentials',
                'openai': 'openai_credentials',
                'claude': 'claude_credentials'
            }
            
            data_key = key_mapping.get(ai_name)
            if not data_key:
                return None
            
            result = security_vault.retrieve_sensitive_data(
                client_id=self.client_id,
                session_token=self.session_token,
                data_key=data_key
            )
            
            if result.get('success'):
                return result.get('data')
            else:
                print(f"❌ Erro ao recuperar {ai_name}: {result.get('error')}")
                return None
                
        except Exception as e:
            print(f"❌ Erro ao recuperar credenciais {ai_name}: {str(e)}")
            return None
    
    def analyze_task_complexity(self, task: str, context: str = "") -> str:
        """Analisa complexidade da tarefa para escolher IA apropriada"""
        
        task_text = (task + " " + context).lower()
        
        # Tarefas simples - usar IA gratuita
        simple_patterns = [
            'traduzir', 'translate', 'tradução',
            'sentimento', 'sentiment', 'emoção',
            'resumir', 'resumo', 'summarize', 'summary',
            'corrigir', 'correção', 'ortografia',
            'classificar', 'categorizar', 'classify',
            'listar', 'lista', 'enumerar',
            'formatar', 'formatação', 'format',
            'resposta simples', 'pergunta básica',
            'validar', 'verificar', 'checar'
        ]
        
        # Tarefas complexas - usar IA paga
        complex_patterns = [
            'arquitetura', 'sistema complexo', 'design pattern',
            'estratégia', 'planejamento estratégico', 'business',
            'otimização avançada', 'performance crítica',
            'debugging complexo', 'troubleshooting avançado',
            'análise financeira', 'análise de risco',
            'tomada de decisão', 'decision making',
            'integração complexa', 'microserviços',
            'machine learning', 'deep learning', 'ai model'
        ]
        
        # Verificar padrões
        if any(pattern in task_text for pattern in simple_patterns):
            return 'simple'
        elif any(pattern in task_text for pattern in complex_patterns):
            return 'complex'
        
        # Análise por tamanho
        if len(task_text) < 200:
            return 'simple'
        elif len(task_text) > 1500:
            return 'complex'
        
        return 'medium'
    
    def choose_optimal_ai(self, task: str, context: str = "") -> Dict[str, Any]:
        """Escolhe a IA mais adequada e econômica"""
        
        complexity = self.analyze_task_complexity(task, context)
        today = datetime.now().strftime('%Y-%m-%d')
        
        # Inicializar uso diário se necessário
        if today not in self.usage_stats['daily_usage']:
            self.usage_stats['daily_usage'][today] = {}
        
        if complexity == 'simple':
            # Tentar IAs gratuitas em ordem de preferência
            preferred_order = ['groq', 'huggingface', 'together', 'ollama']
            
            for ai_name in preferred_order:
                ai_config = self.ai_configs['free_ais'].get(ai_name)
                if not ai_config:
                    continue
                
                # Verificar limite diário
                daily_usage = self.usage_stats['daily_usage'][today].get(ai_name, 0)
                if daily_usage < ai_config['daily_limit']:
                    
                    # Verificar se task é adequada para esta IA
                    task_lower = task.lower()
                    if any(use_case in task_lower for use_case in ai_config['best_for']):
                        return {
                            'provider': ai_name,
                            'config': ai_config,
                            'type': 'free',
                            'estimated_cost': 0.0,
                            'reason': f'Tarefa simples ideal para {ai_config["name"]}'
                        }
            
            # Se nenhuma IA gratuita disponível, usar Claude (mais barato)
            return {
                'provider': 'claude',
                'config': self.ai_configs['paid_ais']['claude'],
                'type': 'paid',
                'estimated_cost': self._estimate_cost(task + context, 'claude'),
                'reason': 'Fallback para Claude - IAs gratuitas indisponíveis'
            }
        
        elif complexity == 'medium':
            # Preferir IAs gratuitas rápidas ou baratas
            if self._check_daily_limit('groq'):
                return {
                    'provider': 'groq',
                    'config': self.ai_configs['free_ais']['groq'],
                    'type': 'free',
                    'estimated_cost': 0.0,
                    'reason': 'Tarefa média - usando Groq gratuito'
                }
            else:
                return {
                    'provider': 'claude',
                    'config': self.ai_configs['paid_ais']['claude'],
                    'type': 'paid',
                    'estimated_cost': self._estimate_cost(task + context, 'claude'),
                    'reason': 'Tarefa média - usando Claude (mais barato)'
                }
        
        else:  # complex
            # Para tarefas complexas, usar sempre IA paga (melhor qualidade)
            return {
                'provider': 'openai',
                'config': self.ai_configs['paid_ais']['openai'],
                'type': 'paid',
                'estimated_cost': self._estimate_cost(task + context, 'openai'),
                'reason': 'Tarefa complexa - usando OpenAI para melhor qualidade'
            }
    
    def _check_daily_limit(self, ai_name: str) -> bool:
        """Verifica se ainda há quota diária disponível"""
        
        today = datetime.now().strftime('%Y-%m-%d')
        if today not in self.usage_stats['daily_usage']:
            return True
        
        daily_usage = self.usage_stats['daily_usage'][today].get(ai_name, 0)
        ai_config = self.ai_configs['free_ais'].get(ai_name)
        
        if ai_config:
            return daily_usage < ai_config['daily_limit']
        
        return False
    
    def _estimate_cost(self, text: str, provider: str) -> float:
        """Estima custo baseado no tamanho do texto"""
        
        # Aproximadamente 4 caracteres = 1 token
        tokens = len(text) / 4
        
        if provider in self.ai_configs['paid_ais']:
            cost_per_1k = self.ai_configs['paid_ais'][provider]['cost_per_1k_tokens']
            return (tokens / 1000) * cost_per_1k
        
        return 0.0
    
    def make_ai_request(self, task: str, context: str = "") -> Dict[str, Any]:
        """Faz request inteligente para IA mais adequada"""
        
        # Escolher IA ótima
        ai_choice = self.choose_optimal_ai(task, context)
        provider = ai_choice['provider']
        
        # Atualizar estatísticas
        self.usage_stats['total_requests'] += 1
        
        if ai_choice['type'] == 'free':
            self.usage_stats['free_requests'] += 1
            # Estimar economia
            openai_cost = self._estimate_cost(task + context, 'openai')
            self.usage_stats['money_saved'] += openai_cost
            
            # Atualizar uso diário
            today = datetime.now().strftime('%Y-%m-%d')
            if today not in self.usage_stats['daily_usage']:
                self.usage_stats['daily_usage'][today] = {}
            
            self.usage_stats['daily_usage'][today][provider] = \
                self.usage_stats['daily_usage'][today].get(provider, 0) + 1
        else:
            self.usage_stats['paid_requests'] += 1
        
        # Fazer request real seria aqui
        # Por enquanto, retornar simulação
        
        return {
            'success': True,
            'provider': provider,
            'type': ai_choice['type'],
            'cost': ai_choice['estimated_cost'],
            'reason': ai_choice['reason'],
            'response': f"[Simulação] Resposta da {ai_choice['config']['name'] if 'name' in ai_choice['config'] else provider} para: {task[:50]}...",
            'tokens_used': len(task + context) / 4,
            'processing_time': 0.5 if ai_choice['type'] == 'free' else 2.0
        }
    
    def get_usage_report(self) -> Dict[str, Any]:
        """Gera relatório de uso e economia"""
        
        total = self.usage_stats['total_requests']
        free = self.usage_stats['free_requests']
        paid = self.usage_stats['paid_requests']
        
        if total == 0:
            return {'error': 'Nenhum request realizado ainda'}
        
        free_percentage = (free / total) * 100
        economy_rate = self.usage_stats['money_saved']
        
        return {
            'total_requests': total,
            'free_requests': free,
            'paid_requests': paid,
            'free_percentage': f"{free_percentage:.1f}%",
            'money_saved': f"${economy_rate:.2f}",
            'estimated_monthly_saving': f"${economy_rate * 30:.2f}",
            'estimated_annual_saving': f"${economy_rate * 365:.2f}",
            'cost_efficiency': 'Excelente' if free_percentage > 70 else 'Boa' if free_percentage > 50 else 'Regular',
            'daily_usage': self.usage_stats['daily_usage']
        }
    
    def setup_free_ai_credentials_in_vault(self):
        """Adiciona credenciais de IAs gratuitas no cofre"""
        
        if not self.authenticate_vault():
            return False
        
        # Credenciais de IAs gratuitas para adicionar ao cofre
        free_ai_credentials = {
            'groq_credentials': {
                'api_key': 'gsk_YOUR_GROQ_API_KEY_HERE',
                'base_url': 'https://api.groq.com/openai/v1',
                'models': ['llama2-70b-4096', 'mixtral-8x7b-32768', 'gemma-7b-it'],
                'daily_limit': 6000,
                'cost': 0.0,
                'provider': 'Groq',
                'signup_url': 'https://console.groq.com/',
                'docs_url': 'https://console.groq.com/docs'
            },
            
            'huggingface_credentials': {
                'api_key': 'hf_YOUR_HUGGINGFACE_TOKEN_HERE',
                'base_url': 'https://api-inference.huggingface.co/models',
                'models': {
                    'sentiment': 'cardiffnlp/twitter-roberta-base-sentiment-latest',
                    'translation': 'Helsinki-NLP/opus-mt-pt-en',
                    'summarization': 'facebook/bart-large-cnn'
                },
                'cost': 0.0,
                'provider': 'Hugging Face',
                'signup_url': 'https://huggingface.co/join',
                'docs_url': 'https://huggingface.co/docs/api-inference/index'
            },
            
            'together_credentials': {
                'api_key': 'YOUR_TOGETHER_API_KEY_HERE',
                'base_url': 'https://api.together.xyz/inference',
                'models': ['togethercomputer/llama-2-7b-chat', 'mistralai/Mistral-7B-Instruct-v0.1'],
                'free_credits': 25.0,
                'provider': 'Together AI',
                'signup_url': 'https://api.together.xyz/signup',
                'docs_url': 'https://docs.together.ai/'
            },
            
            'cohere_credentials': {
                'api_key': 'YOUR_COHERE_API_KEY_HERE',
                'base_url': 'https://api.cohere.ai/v1',
                'models': ['command', 'command-light', 'embed-english-v2.0'],
                'monthly_free_calls': 1000,
                'provider': 'Cohere',
                'signup_url': 'https://dashboard.cohere.ai/register',
                'docs_url': 'https://docs.cohere.ai/'
            }
        }
        
        # Adicionar cada credencial ao cofre
        success_count = 0
        
        for credential_key, credential_data in free_ai_credentials.items():
            try:
                result = security_vault.store_sensitive_data(
                    client_id=self.client_id,
                    session_token=self.session_token,
                    data_key=credential_key,
                    data_value=credential_data,
                    data_type='ai_credentials'
                )
                
                if result.get('success'):
                    print(f"✅ {credential_key} adicionado ao cofre")
                    success_count += 1
                else:
                    print(f"❌ Erro ao adicionar {credential_key}: {result.get('error')}")
                    
            except Exception as e:
                print(f"❌ Erro ao adicionar {credential_key}: {str(e)}")
        
        return success_count == len(free_ai_credentials)

# Instância global do sistema inteligente de IA
smart_ai = JGNEXTSmartAI()

if __name__ == "__main__":
    print("🤖 JGNEXT Smart AI - Sistema Inteligente de IA")
    print("=" * 50)
    
    # Testar análise de tarefas
    test_tasks = [
        "Traduzir este texto para inglês",
        "Analisar o sentimento deste comentário do cliente",
        "Criar uma arquitetura de microserviços completa",
        "Resumir este artigo em 3 parágrafos",
        "Desenvolver estratégia de marketing digital",
        "Corrigir erros de ortografia neste texto",
        "Otimizar algoritmo de machine learning para produção"
    ]
    
    print("\n🧪 TESTANDO ESCOLHA INTELIGENTE DE IA:")
    
    for task in test_tasks:
        ai_choice = smart_ai.choose_optimal_ai(task)
        complexity = smart_ai.analyze_task_complexity(task)
        
        print(f"\n📝 Tarefa: {task}")
        print(f"   🎯 Complexidade: {complexity}")
        print(f"   🤖 IA Escolhida: {ai_choice['provider']}")
        print(f"   💰 Custo: ${ai_choice['estimated_cost']:.4f}")
        print(f"   🆓 Tipo: {ai_choice['type']}")
        print(f"   📊 Razão: {ai_choice['reason']}")
        
        # Simular request
        result = smart_ai.make_ai_request(task)
        if result['success']:
            print(f"   ✅ Request simulado com sucesso")
    
    # Gerar relatório
    print("\n📊 RELATÓRIO DE USO E ECONOMIA:")
    report = smart_ai.get_usage_report()
    
    if 'error' not in report:
        print(f"   📈 Total de requests: {report['total_requests']}")
        print(f"   🆓 Requests gratuitos: {report['free_requests']}")
        print(f"   💳 Requests pagos: {report['paid_requests']}")
        print(f"   📊 Percentual gratuito: {report['free_percentage']}")
        print(f"   💰 Economia total: {report['money_saved']}")
        print(f"   📅 Economia mensal estimada: {report['estimated_monthly_saving']}")
        print(f"   🎯 Eficiência de custo: {report['cost_efficiency']}")
    
    print("\n🎯 PRÓXIMOS PASSOS:")
    print("   1. Obter chaves de API das IAs gratuitas")
    print("   2. Adicionar credenciais no cofre de segurança") 
    print("   3. Implementar requests reais para cada provedor")
    print("   4. Configurar monitoramento automático de limites")
    print("   5. Integrar com sistema JGNEXT existente")
