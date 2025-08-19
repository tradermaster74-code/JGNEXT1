#!/usr/bin/env python3
"""
🧮 JGNEXT - Gerenciador Automático de Créditos IA
Sistema inteligente para compra e gestão de créditos baseado em pagamentos
"""

import os
import json
import requests
import logging
from datetime import datetime, timedelta
from decimal import Decimal
from dataclasses import dataclass
from typing import Dict, Optional, List
from extensions import db
from models.tenant import Tenant
from .ai_credentials_manager import get_ai_credentials_manager

@dataclass
class CreditTransaction:
    """Estrutura para transações de crédito"""
    tenant_id: str
    amount_paid: Decimal
    credits_purchased: int
    ai_platform: str
    transaction_id: str
    timestamp: datetime
    margin_percentage: float

class AIProviderConfig:
    """Configuração dos provedores de IA"""
    
    PROVIDERS = {
        'openai': {
            'name': 'OpenAI GPT',
            'cost_per_1k_tokens': 0.002,  # $0.002 por 1k tokens
            'api_endpoint': 'https://api.openai.com/v1/chat/completions',
            'headers': {'Authorization': 'Bearer {api_key}'},
            'credit_conversion': 1000  # 1 crédito = 1000 tokens
        },
        'anthropic': {
            'name': 'Claude AI',
            'cost_per_1k_tokens': 0.008,
            'api_endpoint': 'https://api.anthropic.com/v1/messages',
            'headers': {'x-api-key': '{api_key}'},
            'credit_conversion': 1000
        },
        'groq': {
            'name': 'Groq LLaMA',
            'cost_per_1k_tokens': 0.0002,  # Muito mais barato
            'api_endpoint': 'https://api.groq.com/openai/v1/chat/completions',
            'headers': {'Authorization': 'Bearer {api_key}'},
            'credit_conversion': 10000  # 1 crédito = 10k tokens (mais barato)
        },
        'together': {
            'name': 'Together AI',
            'cost_per_1k_tokens': 0.0008,
            'api_endpoint': 'https://api.together.xyz/inference',
            'headers': {'Authorization': 'Bearer {api_key}'},
            'credit_conversion': 5000
        }
    }

class AICreditManager:
    """Gerenciador inteligente de créditos IA"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.margin_target = 0.65  # 65% de margem mínima
        self.critical_threshold = 100  # Créditos críticos
        self.warning_threshold = 500   # Aviso de poucos créditos
        
    def process_payment_to_credits(self, payment_data: Dict) -> Dict:
        """
        🎯 Processa pagamento e converte automaticamente em créditos IA
        
        Args:
            payment_data: {
                'tenant_id': str,
                'amount_paid': Decimal,
                'currency': str,
                'stripe_payment_id': str,
                'plan_name': str
            }
        
        Returns:
            Resultado da compra de créditos
        """
        try:
            tenant_id = payment_data['tenant_id']
            amount_paid = Decimal(str(payment_data['amount_paid']))
            
            # Calcular valor para compra de créditos (35% do pagamento)
            credit_budget = amount_paid * Decimal('0.35')
            
            self.logger.info(f"💰 Processando pagamento para {tenant_id}")
            self.logger.info(f"   Valor total: ${amount_paid}")
            self.logger.info(f"   Orçamento para IA: ${credit_budget} (35%)")
            self.logger.info(f"   Margem empresa: ${amount_paid * Decimal('0.65')} (65%)")
            
            # Escolher melhor provedor baseado no orçamento
            best_provider = self._select_optimal_provider(credit_budget)
            
            # Comprar créditos
            purchase_result = self._purchase_credits(
                tenant_id=tenant_id,
                budget=credit_budget,
                provider=best_provider,
                payment_reference=payment_data['stripe_payment_id']
            )
            
            # Registrar transação
            transaction = CreditTransaction(
                tenant_id=tenant_id,
                amount_paid=amount_paid,
                credits_purchased=purchase_result['credits_bought'],
                ai_platform=best_provider,
                transaction_id=payment_data['stripe_payment_id'],
                timestamp=datetime.utcnow(),
                margin_percentage=65.0
            )
            
            # Salvar no banco
            self._save_credit_transaction(transaction)
            
            # Atualizar saldo do tenant
            self._update_tenant_credits(tenant_id, purchase_result['credits_bought'])
            
            return {
                'success': True,
                'credits_purchased': purchase_result['credits_bought'],
                'provider': best_provider,
                'budget_used': float(credit_budget),
                'company_margin': float(amount_paid * Decimal('0.65')),
                'margin_percentage': 65.0,
                'new_balance': self._get_tenant_credit_balance(tenant_id)
            }
            
        except Exception as e:
            self.logger.error(f"❌ Erro ao processar pagamento para créditos: {e}")
            return {
                'success': False,
                'error': str(e),
                'credits_purchased': 0
            }
    
    def _select_optimal_provider(self, budget: Decimal) -> str:
        """Seleciona o provedor mais eficiente para o orçamento"""
        
        best_provider = 'groq'  # Padrão: mais barato
        best_credits_per_dollar = 0
        
        for provider, config in AIProviderConfig.PROVIDERS.items():
            cost_per_credit = config['cost_per_1k_tokens'] * (config['credit_conversion'] / 1000)
            credits_per_dollar = 1.0 / cost_per_credit if cost_per_credit > 0 else 0
            
            if credits_per_dollar > best_credits_per_dollar:
                best_credits_per_dollar = credits_per_dollar
                best_provider = provider
        
        self.logger.info(f"🎯 Provedor selecionado: {best_provider}")
        self.logger.info(f"   Eficiência: {best_credits_per_dollar:.0f} créditos por dólar")
        
        return best_provider
    
    def _purchase_credits(self, tenant_id: str, budget: Decimal, 
                         provider: str, payment_reference: str) -> Dict:
        """Efetua compra de créditos no provedor selecionado"""
        
        try:
            config = AIProviderConfig.PROVIDERS[provider]
            cost_per_credit = config['cost_per_1k_tokens'] * (config['credit_conversion'] / 1000)
            
            # Calcular quantos créditos podemos comprar
            credits_to_buy = int(float(budget) / cost_per_credit)
            actual_cost = credits_to_buy * cost_per_credit
            
            self.logger.info(f"💳 Comprando créditos em {provider}")
            self.logger.info(f"   Créditos: {credits_to_buy:,}")
            self.logger.info(f"   Custo real: ${actual_cost:.4f}")
            self.logger.info(f"   Economia: ${float(budget) - actual_cost:.4f}")
            
            # Simular compra (em produção, chamar API real do provedor)
            purchase_success = self._simulate_credit_purchase(provider, credits_to_buy, actual_cost)
            
            if purchase_success:
                return {
                    'credits_bought': credits_to_buy,
                    'cost': actual_cost,
                    'provider': provider,
                    'savings': float(budget) - actual_cost
                }
            else:
                raise Exception(f"Falha na compra de créditos em {provider}")
                
        except Exception as e:
            self.logger.error(f"❌ Erro na compra de créditos: {e}")
            # Fallback: usar Groq (mais barato) se falhar
            if provider != 'groq':
                return self._purchase_credits(tenant_id, budget, 'groq', payment_reference)
            else:
                raise e
    
    def _simulate_credit_purchase(self, provider: str, credits: int, cost: float) -> bool:
        """Compra créditos usando credenciais armazenadas no cofre"""
        
        try:
            # Obter gerenciador de credenciais
            cred_manager = get_ai_credentials_manager()
            
            # Mapear provedor para serviço
            service_map = {
                'openai': 'openai',
                'anthropic': 'claude',
                'groq': 'groq',
                'together': 'together'
            }
            
            service = service_map.get(provider)
            
            if service in ['openai', 'claude']:
                # Usar credenciais do cofre para OpenAI e Claude
                self.logger.info(f"🔐 Comprando créditos {provider} usando credenciais do cofre")
                
                result = cred_manager.purchase_credits_with_stored_credentials(
                    service=service,
                    amount=credits
                )
                
                if result['success']:
                    self.logger.info(f"✅ Compra realizada com sucesso!")
                    self.logger.info(f"   Transaction ID: {result.get('transaction_id')}")
                    self.logger.info(f"   Conta usada: {result.get('account_used')}")
                    self.logger.info(f"   Custo: ${result.get('cost_usd', cost):.4f}")
                    return True
                else:
                    self.logger.error(f"❌ Erro na compra: {result.get('error')}")
                    return False
                    
            else:
                # Para outros provedores, usar simulação
                self.logger.info(f"🔄 Simulando compra em {provider} (API direta)")
                self.logger.info(f"   POST {AIProviderConfig.PROVIDERS[provider]['api_endpoint']}")
                self.logger.info(f"   Payload: {{'credits': {credits}, 'cost': {cost}}}")
                
                # Simular sucesso (99% das vezes)
                import random
                return random.random() > 0.01
                
        except Exception as e:
            self.logger.error(f"❌ Erro na compra de créditos: {str(e)}")
            return False
    
    def _save_credit_transaction(self, transaction: CreditTransaction):
        """Salva transação de crédito no banco"""
        
        # Criar tabela se não existir
        try:
            db.engine.execute("""
                CREATE TABLE IF NOT EXISTS ai_credit_transactions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    tenant_id VARCHAR(64) NOT NULL,
                    amount_paid DECIMAL(10,2) NOT NULL,
                    credits_purchased INTEGER NOT NULL,
                    ai_platform VARCHAR(50) NOT NULL,
                    transaction_id VARCHAR(100) NOT NULL,
                    timestamp DATETIME NOT NULL,
                    margin_percentage DECIMAL(5,2) NOT NULL,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Inserir transação
            db.engine.execute("""
                INSERT INTO ai_credit_transactions 
                (tenant_id, amount_paid, credits_purchased, ai_platform, 
                 transaction_id, timestamp, margin_percentage)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                transaction.tenant_id,
                float(transaction.amount_paid),
                transaction.credits_purchased,
                transaction.ai_platform,
                transaction.transaction_id,
                transaction.timestamp,
                transaction.margin_percentage
            ))
            
            self.logger.info(f"💾 Transação salva para {transaction.tenant_id}")
            
        except Exception as e:
            self.logger.error(f"❌ Erro ao salvar transação: {e}")
    
    def _update_tenant_credits(self, tenant_id: str, credits_to_add: int):
        """Atualiza saldo de créditos do tenant"""
        
        try:
            # Buscar tenant
            tenant = Tenant.query.filter_by(id=tenant_id).first()
            
            if tenant:
                # Adicionar créditos ao saldo atual
                current_credits = getattr(tenant, 'ai_credits', 0)
                new_balance = current_credits + credits_to_add
                
                # Atualizar (adicionar coluna se não existir)
                try:
                    tenant.ai_credits = new_balance
                except AttributeError:
                    # Adicionar coluna ai_credits se não existir
                    db.engine.execute("""
                        ALTER TABLE tenant ADD COLUMN ai_credits INTEGER DEFAULT 0
                    """)
                    tenant.ai_credits = new_balance
                
                # Atualizar timestamp de última compra
                tenant.last_credit_purchase = datetime.utcnow()
                
                db.session.commit()
                
                self.logger.info(f"✅ Créditos atualizados para {tenant_id}")
                self.logger.info(f"   Saldo anterior: {current_credits:,}")
                self.logger.info(f"   Adicionados: {credits_to_add:,}")
                self.logger.info(f"   Novo saldo: {new_balance:,}")
                
            else:
                self.logger.warning(f"⚠️ Tenant {tenant_id} não encontrado")
                
        except Exception as e:
            self.logger.error(f"❌ Erro ao atualizar créditos: {e}")
    
    def _get_tenant_credit_balance(self, tenant_id: str) -> int:
        """Retorna saldo atual de créditos do tenant"""
        
        try:
            tenant = Tenant.query.filter_by(id=tenant_id).first()
            return getattr(tenant, 'ai_credits', 0) if tenant else 0
        except Exception:
            return 0
    
    def check_credit_levels(self, tenant_id: str) -> Dict:
        """Verifica níveis de crédito e gera alertas"""
        
        balance = self._get_tenant_credit_balance(tenant_id)
        
        status = {
            'tenant_id': tenant_id,
            'current_balance': balance,
            'status': 'ok',
            'can_use_ai': True,
            'alert_level': 'none',
            'message': ''
        }
        
        if balance <= self.critical_threshold:
            status.update({
                'status': 'critical',
                'can_use_ai': False,
                'alert_level': 'critical',
                'message': f'Créditos críticos! Saldo: {balance}. Chamadas IA suspensas.'
            })
            
            # Notificar admin
            self._notify_admin_critical_credits(tenant_id, balance)
            
        elif balance <= self.warning_threshold:
            status.update({
                'status': 'warning',
                'can_use_ai': True,
                'alert_level': 'warning',
                'message': f'Poucos créditos restantes: {balance}. Considere renovar plano.'
            })
        
        return status
    
    def _notify_admin_critical_credits(self, tenant_id: str, balance: int):
        """Notifica admin sobre créditos críticos"""
        
        try:
            # Log crítico
            self.logger.critical(f"🚨 CRÉDITOS CRÍTICOS: {tenant_id} - Saldo: {balance}")
            
            # Salvar alerta no banco
            db.engine.execute("""
                INSERT INTO admin_alerts (tenant_id, alert_type, message, severity, created_at)
                VALUES (?, ?, ?, ?, ?)
            """, (
                tenant_id,
                'credit_critical',
                f'Tenant {tenant_id} ficou sem créditos IA (saldo: {balance})',
                'critical',
                datetime.utcnow()
            ))
            
            # TODO: Enviar email/Slack para admin
            
        except Exception as e:
            self.logger.error(f"❌ Erro ao notificar admin: {e}")
    
    def consume_credits(self, tenant_id: str, tokens_used: int, provider: str = 'groq') -> Dict:
        """Consome créditos de uma chamada IA"""
        
        try:
            # Verificar se pode usar IA
            credit_status = self.check_credit_levels(tenant_id)
            
            if not credit_status['can_use_ai']:
                return {
                    'success': False,
                    'error': 'Créditos insuficientes. Chamadas IA suspensas.',
                    'balance': credit_status['current_balance']
                }
            
            # Calcular créditos a consumir
            config = AIProviderConfig.PROVIDERS.get(provider, AIProviderConfig.PROVIDERS['groq'])
            credits_to_consume = max(1, tokens_used // config['credit_conversion'])
            
            # Atualizar saldo
            current_balance = self._get_tenant_credit_balance(tenant_id)
            new_balance = max(0, current_balance - credits_to_consume)
            
            # Atualizar no banco
            tenant = Tenant.query.filter_by(id=tenant_id).first()
            if tenant:
                tenant.ai_credits = new_balance
                db.session.commit()
            
            # Log de consumo
            self._log_credit_consumption(tenant_id, credits_to_consume, tokens_used, provider)
            
            return {
                'success': True,
                'credits_consumed': credits_to_consume,
                'tokens_used': tokens_used,
                'previous_balance': current_balance,
                'new_balance': new_balance,
                'provider': provider
            }
            
        except Exception as e:
            self.logger.error(f"❌ Erro ao consumir créditos: {e}")
            return {
                'success': False,
                'error': str(e),
                'balance': 0
            }
    
    def _log_credit_consumption(self, tenant_id: str, credits: int, tokens: int, provider: str):
        """Registra consumo de créditos"""
        
        try:
            # Criar tabela se necessário
            db.engine.execute("""
                CREATE TABLE IF NOT EXISTS ai_credit_consumption (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    tenant_id VARCHAR(64) NOT NULL,
                    credits_consumed INTEGER NOT NULL,
                    tokens_used INTEGER NOT NULL,
                    provider VARCHAR(50) NOT NULL,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Inserir log
            db.engine.execute("""
                INSERT INTO ai_credit_consumption 
                (tenant_id, credits_consumed, tokens_used, provider)
                VALUES (?, ?, ?, ?)
            """, (tenant_id, credits, tokens, provider))
            
        except Exception as e:
            self.logger.error(f"❌ Erro ao logar consumo: {e}")
    
    def get_credit_analytics(self, tenant_id: str) -> Dict:
        """Retorna analytics de uso de créditos"""
        
        try:
            # Buscar dados de consumo dos últimos 30 dias
            thirty_days_ago = datetime.utcnow() - timedelta(days=30)
            
            consumption_data = db.engine.execute("""
                SELECT 
                    DATE(timestamp) as date,
                    SUM(credits_consumed) as daily_credits,
                    SUM(tokens_used) as daily_tokens,
                    provider
                FROM ai_credit_consumption 
                WHERE tenant_id = ? AND timestamp >= ?
                GROUP BY DATE(timestamp), provider
                ORDER BY date DESC
            """, (tenant_id, thirty_days_ago)).fetchall()
            
            # Buscar dados de compras
            purchase_data = db.engine.execute("""
                SELECT 
                    SUM(credits_purchased) as total_purchased,
                    SUM(amount_paid) as total_spent,
                    COUNT(*) as purchase_count
                FROM ai_credit_transactions 
                WHERE tenant_id = ?
            """, (tenant_id,)).fetchone()
            
            current_balance = self._get_tenant_credit_balance(tenant_id)
            
            return {
                'tenant_id': tenant_id,
                'current_balance': current_balance,
                'total_purchased': purchase_data[0] if purchase_data[0] else 0,
                'total_spent': float(purchase_data[1]) if purchase_data[1] else 0.0,
                'purchase_count': purchase_data[2] if purchase_data[2] else 0,
                'daily_consumption': [
                    {
                        'date': row[0],
                        'credits': row[1],
                        'tokens': row[2],
                        'provider': row[3]
                    }
                    for row in consumption_data
                ],
                'efficiency_ratio': self._calculate_efficiency_ratio(tenant_id)
            }
            
        except Exception as e:
            self.logger.error(f"❌ Erro ao buscar analytics: {e}")
            return {
                'tenant_id': tenant_id,
                'current_balance': 0,
                'error': str(e)
            }
    
    def _calculate_efficiency_ratio(self, tenant_id: str) -> float:
        """Calcula eficiência de uso de créditos"""
        
        try:
            # Buscar consumo vs compras
            result = db.engine.execute("""
                SELECT 
                    COALESCE(SUM(t.credits_purchased), 0) as purchased,
                    COALESCE(SUM(c.credits_consumed), 0) as consumed
                FROM 
                    (SELECT credits_purchased FROM ai_credit_transactions WHERE tenant_id = ?) t
                FULL OUTER JOIN 
                    (SELECT credits_consumed FROM ai_credit_consumption WHERE tenant_id = ?) c
                ON 1=1
            """, (tenant_id, tenant_id)).fetchone()
            
            if result and result[0] > 0:
                return round((result[1] / result[0]) * 100, 2)
            
            return 0.0
            
        except Exception:
            return 0.0

# Instância global do gerenciador
ai_credit_manager = AICreditManager()
