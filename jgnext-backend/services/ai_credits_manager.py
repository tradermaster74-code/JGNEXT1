"""
🤖 GERENCIADOR DE CRÉDITOS DE IA - JGNEXT
=======================================
Sistema inteligente para controle de créditos e gastos de IA
"""

import sqlite3
import json
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
import os

@dataclass
class AIProvider:
    name: str
    is_free: bool
    cost_per_token: float
    daily_limit: int
    monthly_limit: int
    current_usage: int
    status: str

@dataclass
class CreditPlan:
    plan_id: str
    plan_name: str
    plan_value: float
    total_credits: int
    ai_budget_percentage: float
    ai_budget_value: float
    credits_per_real: int

class AICreditsManager:
    def __init__(self, db_path: str = "ai_credits.db"):
        self.db_path = db_path
        self.init_database()
        
        # Configuração dos planos
        self.plans = {
            "basico": CreditPlan(
                plan_id="basico",
                plan_name="Plano Básico",
                plan_value=97.0,
                total_credits=65000,
                ai_budget_percentage=0.34,  # 34% para IA
                ai_budget_value=32.98,      # R$ 32,98
                credits_per_real=1970       # 65000 créditos / 32.98 = ~1970 por real
            ),
            "profissional": CreditPlan(
                plan_id="profissional", 
                plan_name="Plano Profissional",
                plan_value=197.0,
                total_credits=140000,
                ai_budget_percentage=0.34,
                ai_budget_value=66.98,
                credits_per_real=2090
            ),
            "empresarial": CreditPlan(
                plan_id="empresarial",
                plan_name="Plano Empresarial", 
                plan_value=397.0,
                total_credits=300000,
                ai_budget_percentage=0.34,
                ai_budget_value=134.98,
                credits_per_real=2223
            ),
            "premium": CreditPlan(
                plan_id="premium",
                plan_name="Plano Premium",
                plan_value=697.0,
                total_credits=580000,
                ai_budget_percentage=0.34,
                ai_budget_value=236.98,
                credits_per_real=2447
            )
        }
        
        # Provedores de IA
        self.ai_providers = {
            "groq": AIProvider(
                name="Groq",
                is_free=True,
                cost_per_token=0.0,
                daily_limit=6000,
                monthly_limit=180000,
                current_usage=0,
                status="active"
            ),
            "huggingface": AIProvider(
                name="Hugging Face",
                is_free=True,
                cost_per_token=0.0,
                daily_limit=1000,
                monthly_limit=30000,
                current_usage=0,
                status="active"
            ),
            "cohere": AIProvider(
                name="Cohere",
                is_free=True,
                cost_per_token=0.0,
                daily_limit=33,  # 1000/mês ÷ 30 dias
                monthly_limit=1000,
                current_usage=0,
                status="active"
            ),
            "together": AIProvider(
                name="Together AI",
                is_free=True,  # Até esgotar $25 gratuitos
                cost_per_token=0.0,
                daily_limit=500,
                monthly_limit=15000,
                current_usage=0,
                status="active"
            ),
            "openai": AIProvider(
                name="OpenAI GPT-4",
                is_free=False,
                cost_per_token=0.00003,  # $0.03/1K tokens
                daily_limit=999999,
                monthly_limit=999999,
                current_usage=0,
                status="active"
            ),
            "claude": AIProvider(
                name="Claude (Anthropic)",
                is_free=False,
                cost_per_token=0.000015,  # $0.015/1K tokens
                daily_limit=999999,
                monthly_limit=999999,
                current_usage=0,
                status="active"
            ),
            "ollama": AIProvider(
                name="Ollama (Local)",
                is_free=True,
                cost_per_token=0.0,
                daily_limit=999999,  # Ilimitado local
                monthly_limit=999999,
                current_usage=0,
                status="active"
            )
        }

    def init_database(self):
        """Inicializa o banco de dados de créditos"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Tabela de usuários e créditos
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS user_credits (
                user_id TEXT PRIMARY KEY,
                plan_id TEXT,
                total_credits INTEGER,
                used_credits INTEGER,
                remaining_credits INTEGER,
                ai_budget_value REAL,
                spent_value REAL,
                created_at TIMESTAMP,
                updated_at TIMESTAMP
            )
        ''')
        
        # Tabela de uso por IA
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS ai_usage (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id TEXT,
                ai_provider TEXT,
                task_type TEXT,
                tokens_used INTEGER,
                cost_usd REAL,
                cost_brl REAL,
                credits_deducted INTEGER,
                timestamp TIMESTAMP,
                task_complexity TEXT
            )
        ''')
        
        # Tabela de estatísticas diárias
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS daily_stats (
                date TEXT,
                ai_provider TEXT,
                total_requests INTEGER,
                total_tokens INTEGER,
                total_cost_usd REAL,
                total_cost_brl REAL,
                free_requests INTEGER,
                paid_requests INTEGER,
                PRIMARY KEY (date, ai_provider)
            )
        ''')
        
        # Tabela de compras automáticas
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS auto_purchases (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ai_provider TEXT,
                amount_usd REAL,
                amount_brl REAL,
                credits_purchased INTEGER,
                purchase_reason TEXT,
                timestamp TIMESTAMP,
                status TEXT
            )
        ''')
        
        conn.commit()
        conn.close()

    def classify_task_complexity(self, task: str, context: str = "") -> str:
        """Classifica complexidade da tarefa para escolher IA apropriada"""
        
        task_lower = task.lower()
        context_lower = context.lower()
        
        # Palavras-chave para tarefas simples (IA gratuita)
        simple_keywords = [
            'traduzir', 'tradução', 'translate', 'sentimento', 'sentiment',
            'resumir', 'resumo', 'summarize', 'classificar', 'classify',
            'resposta simples', 'pergunta básica', 'correção', 'formatação'
        ]
        
        # Palavras-chave para tarefas complexas (IA paga)
        complex_keywords = [
            'código complexo', 'arquitetura', 'design pattern', 'análise profunda',
            'estratégia', 'planejamento', 'debugging avançado', 'otimização',
            'integração complexa', 'sistema completo', 'tomada de decisão',
            'análise financeira', 'business intelligence'
        ]
        
        if any(keyword in task_lower or keyword in context_lower for keyword in simple_keywords):
            return 'simple'
        elif any(keyword in task_lower or keyword in context_lower for keyword in complex_keywords):
            return 'complex'
        
        # Verificar tamanho do texto
        total_text = len(task + context)
        if total_text < 500:
            return 'simple'
        elif total_text > 2000:
            return 'complex'
            
        return 'medium'

    def get_best_ai_provider(self, user_id: str, task: str, context: str = "") -> Dict:
        """Escolhe o melhor provedor de IA baseado na complexidade e disponibilidade"""
        
        complexity = self.classify_task_complexity(task, context)
        estimated_tokens = len(task + context) // 4  # ~4 chars por token
        
        # Verificar créditos do usuário
        user_credits = self.get_user_credits(user_id)
        if user_credits['remaining_credits'] <= 0:
            return {
                'error': 'Créditos insuficientes',
                'action': 'upgrade_plan'
            }
        
        # Estratégia de seleção
        if complexity == 'simple':
            # Tentar IAs gratuitas primeiro
            for provider_name in ['groq', 'huggingface', 'cohere', 'together', 'ollama']:
                provider = self.ai_providers[provider_name]
                if provider.status == 'active' and self._check_daily_limit(provider_name):
                    return {
                        'provider': provider_name,
                        'provider_info': provider,
                        'estimated_cost': 0.0,
                        'estimated_tokens': estimated_tokens,
                        'credits_cost': max(1, estimated_tokens // 100),  # Mínimo 1 crédito
                        'complexity': complexity
                    }
        
        elif complexity == 'medium':
            # Groq primeiro (rápido), depois Claude (mais barato que GPT)
            if self._check_daily_limit('groq'):
                provider = self.ai_providers['groq']
                return {
                    'provider': 'groq',
                    'provider_info': provider,
                    'estimated_cost': 0.0,
                    'estimated_tokens': estimated_tokens,
                    'credits_cost': max(1, estimated_tokens // 100),
                    'complexity': complexity
                }
            else:
                # Usar Claude (mais barato)
                provider = self.ai_providers['claude']
                cost_usd = estimated_tokens * provider.cost_per_token
                cost_brl = cost_usd * 5.5  # Taxa de câmbio aproximada
                credits_cost = max(5, int(cost_brl * 1000))  # Converter para créditos
                
                return {
                    'provider': 'claude',
                    'provider_info': provider,
                    'estimated_cost': cost_usd,
                    'estimated_tokens': estimated_tokens,
                    'credits_cost': credits_cost,
                    'complexity': complexity
                }
        
        else:  # complex
            # GPT-4 para tarefas complexas
            provider = self.ai_providers['openai']
            cost_usd = estimated_tokens * provider.cost_per_token
            cost_brl = cost_usd * 5.5
            credits_cost = max(10, int(cost_brl * 1000))
            
            return {
                'provider': 'openai',
                'provider_info': provider,
                'estimated_cost': cost_usd,
                'estimated_tokens': estimated_tokens,
                'credits_cost': credits_cost,
                'complexity': complexity
            }

    def _check_daily_limit(self, provider_name: str) -> bool:
        """Verifica se o provedor ainda tem quota diária disponível"""
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        today = datetime.now().strftime('%Y-%m-%d')
        cursor.execute('''
            SELECT total_requests FROM daily_stats 
            WHERE date = ? AND ai_provider = ?
        ''', (today, provider_name))
        
        result = cursor.fetchone()
        conn.close()
        
        if result:
            daily_usage = result[0]
            daily_limit = self.ai_providers[provider_name].daily_limit
            return daily_usage < daily_limit
        
        return True  # Se não há registro, ainda tem quota

    def create_user_credits(self, user_id: str, plan_id: str) -> Dict:
        """Cria conta de créditos para novo usuário"""
        
        if plan_id not in self.plans:
            return {'error': 'Plano inválido'}
        
        plan = self.plans[plan_id]
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT OR REPLACE INTO user_credits 
            (user_id, plan_id, total_credits, used_credits, remaining_credits, 
             ai_budget_value, spent_value, created_at, updated_at)
            VALUES (?, ?, ?, 0, ?, ?, 0, ?, ?)
        ''', (
            user_id, plan_id, plan.total_credits, plan.total_credits,
            plan.ai_budget_value, datetime.now(), datetime.now()
        ))
        
        conn.commit()
        conn.close()
        
        return {
            'success': True,
            'user_id': user_id,
            'plan': plan.plan_name,
            'total_credits': plan.total_credits,
            'ai_budget': plan.ai_budget_value
        }

    def get_user_credits(self, user_id: str) -> Dict:
        """Obtém informações de créditos do usuário"""
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT plan_id, total_credits, used_credits, remaining_credits,
                   ai_budget_value, spent_value
            FROM user_credits WHERE user_id = ?
        ''', (user_id,))
        
        result = cursor.fetchone()
        conn.close()
        
        if not result:
            return {'error': 'Usuário não encontrado'}
        
        plan_id, total, used, remaining, budget, spent = result
        plan = self.plans.get(plan_id, self.plans['basico'])
        
        return {
            'user_id': user_id,
            'plan_id': plan_id,
            'plan_name': plan.plan_name,
            'total_credits': total,
            'used_credits': used,
            'remaining_credits': remaining,
            'ai_budget_value': budget,
            'spent_value': spent,
            'usage_percentage': (used / total * 100) if total > 0 else 0,
            'budget_remaining': budget - spent
        }

    def deduct_credits(self, user_id: str, provider: str, tokens_used: int, 
                      task_type: str, complexity: str) -> Dict:
        """Deduz créditos após uso de IA"""
        
        # Calcular custo
        provider_info = self.ai_providers[provider]
        cost_usd = tokens_used * provider_info.cost_per_token if not provider_info.is_free else 0.0
        cost_brl = cost_usd * 5.5
        
        # Calcular créditos a deduzir
        if provider_info.is_free:
            credits_deducted = max(1, tokens_used // 100)  # IAs gratuitas: mínimo 1 crédito
        else:
            credits_deducted = max(5, int(cost_brl * 1000))  # IAs pagas: baseado no custo
        
        # Atualizar banco
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Deduzir créditos do usuário
        cursor.execute('''
            UPDATE user_credits 
            SET used_credits = used_credits + ?,
                remaining_credits = remaining_credits - ?,
                spent_value = spent_value + ?,
                updated_at = ?
            WHERE user_id = ?
        ''', (credits_deducted, credits_deducted, cost_brl, datetime.now(), user_id))
        
        # Registrar uso
        cursor.execute('''
            INSERT INTO ai_usage 
            (user_id, ai_provider, task_type, tokens_used, cost_usd, cost_brl,
             credits_deducted, timestamp, task_complexity)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            user_id, provider, task_type, tokens_used, cost_usd, cost_brl,
            credits_deducted, datetime.now(), complexity
        ))
        
        # Atualizar estatísticas diárias
        today = datetime.now().strftime('%Y-%m-%d')
        cursor.execute('''
            INSERT OR REPLACE INTO daily_stats 
            (date, ai_provider, total_requests, total_tokens, total_cost_usd, total_cost_brl,
             free_requests, paid_requests)
            VALUES (?, ?, 
                    COALESCE((SELECT total_requests FROM daily_stats WHERE date = ? AND ai_provider = ?), 0) + 1,
                    COALESCE((SELECT total_tokens FROM daily_stats WHERE date = ? AND ai_provider = ?), 0) + ?,
                    COALESCE((SELECT total_cost_usd FROM daily_stats WHERE date = ? AND ai_provider = ?), 0) + ?,
                    COALESCE((SELECT total_cost_brl FROM daily_stats WHERE date = ? AND ai_provider = ?), 0) + ?,
                    COALESCE((SELECT free_requests FROM daily_stats WHERE date = ? AND ai_provider = ?), 0) + ?,
                    COALESCE((SELECT paid_requests FROM daily_stats WHERE date = ? AND ai_provider = ?), 0) + ?)
        ''', (
            today, provider,
            today, provider,
            today, provider, tokens_used,
            today, provider, cost_usd,
            today, provider, cost_brl,
            today, provider, 1 if provider_info.is_free else 0,
            today, provider, 0 if provider_info.is_free else 1
        ))
        
        conn.commit()
        conn.close()
        
        return {
            'success': True,
            'credits_deducted': credits_deducted,
            'cost_usd': cost_usd,
            'cost_brl': cost_brl,
            'provider': provider,
            'tokens_used': tokens_used
        }

    def get_ai_dashboard_data(self) -> Dict:
        """Obtém dados para o dashboard do cockpit"""
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Estatísticas gerais
        today = datetime.now().strftime('%Y-%m-%d')
        cursor.execute('''
            SELECT 
                SUM(total_requests) as total_requests,
                SUM(total_tokens) as total_tokens,
                SUM(total_cost_usd) as total_cost_usd,
                SUM(total_cost_brl) as total_cost_brl,
                SUM(free_requests) as free_requests,
                SUM(paid_requests) as paid_requests
            FROM daily_stats WHERE date = ?
        ''', (today,))
        
        daily_stats = cursor.fetchone()
        
        # Estatísticas por provedor
        cursor.execute('''
            SELECT ai_provider, total_requests, total_tokens, total_cost_usd, 
                   free_requests, paid_requests
            FROM daily_stats WHERE date = ?
        ''', (today,))
        
        provider_stats = cursor.fetchall()
        
        # Total de usuários ativos
        cursor.execute('SELECT COUNT(*) FROM user_credits WHERE remaining_credits > 0')
        active_users = cursor.fetchone()[0]
        
        # Receita total estimada (soma dos valores dos planos ativos)
        cursor.execute('''
            SELECT uc.plan_id, COUNT(*) as count
            FROM user_credits uc 
            WHERE uc.remaining_credits > 0
            GROUP BY uc.plan_id
        ''')
        
        plan_distribution = cursor.fetchall()
        
        conn.close()
        
        # Calcular receita
        total_revenue = 0
        for plan_id, count in plan_distribution:
            if plan_id in self.plans:
                total_revenue += self.plans[plan_id].plan_value * count
        
        # Calcular economia com IAs gratuitas
        total_free_requests = daily_stats[4] if daily_stats[4] else 0
        estimated_savings = total_free_requests * 0.002 * 5.5  # ~$0.002/request * R$5.5
        
        return {
            'daily_summary': {
                'total_requests': daily_stats[0] or 0,
                'total_tokens': daily_stats[1] or 0,
                'total_cost_usd': daily_stats[2] or 0,
                'total_cost_brl': daily_stats[3] or 0,
                'free_requests': daily_stats[4] or 0,
                'paid_requests': daily_stats[5] or 0,
                'savings_brl': estimated_savings
            },
            'provider_stats': [
                {
                    'provider': row[0],
                    'requests': row[1],
                    'tokens': row[2],
                    'cost_usd': row[3],
                    'free_requests': row[4],
                    'paid_requests': row[5],
                    'is_free': self.ai_providers.get(row[0], AIProvider('', True, 0, 0, 0, 0, '')).is_free
                }
                for row in provider_stats
            ],
            'business_metrics': {
                'active_users': active_users,
                'total_revenue': total_revenue,
                'ai_budget_total': total_revenue * 0.34,
                'profit_margin': total_revenue * 0.66,
                'cost_optimization': estimated_savings
            },
            'ai_providers': {
                name: {
                    'name': provider.name,
                    'is_free': provider.is_free,
                    'status': provider.status,
                    'daily_limit': provider.daily_limit,
                    'cost_per_token': provider.cost_per_token
                }
                for name, provider in self.ai_providers.items()
            }
        }

# Instância global
ai_credits_manager = AICreditsManager()
