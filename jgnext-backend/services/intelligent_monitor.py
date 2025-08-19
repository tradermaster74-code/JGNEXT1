#!/usr/bin/env python3
"""
📊 JGNEXT - Sistema de Monitoramento Inteligente 24/7
Monitora VPS, consumo de IA, créditos e auto-recovery
"""

import os
import psutil
import time
import json
import logging
import threading
import subprocess
import requests
from datetime import datetime, timedelta
from dataclasses import dataclass, asdict
from typing import Dict, List, Optional
from collections import deque
from extensions import db
from services.ai_credit_manager import ai_credit_manager

@dataclass
class SystemMetrics:
    """Estrutura para métricas do sistema"""
    timestamp: datetime
    cpu_percent: float
    memory_percent: float
    disk_percent: float
    network_sent: int
    network_recv: int
    active_connections: int
    load_average: float
    temperature: Optional[float] = None

@dataclass
class ServiceStatus:
    """Status de um serviço"""
    name: str
    status: str  # running, stopped, error
    pid: Optional[int]
    memory_mb: float
    cpu_percent: float
    restart_count: int
    last_restart: Optional[datetime]
    uptime_seconds: int

@dataclass
class AIUsageMetrics:
    """Métricas de uso de IA por tenant"""
    tenant_id: str
    tokens_used_hour: int
    tokens_used_day: int
    credits_remaining: int
    api_calls_hour: int
    avg_response_time_ms: float
    error_rate_percent: float
    provider: str

class IntelligentMonitor:
    """Monitor inteligente do sistema JGNEXT"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.is_monitoring = False
        
        # Configurações
        self.check_interval = 60  # Verificar a cada 60 segundos
        self.metrics_retention = 1440  # Manter 24h de dados (1440 minutos)
        self.auto_restart_enabled = True
        self.alert_thresholds = {
            'cpu_percent': 85.0,
            'memory_percent': 90.0,
            'disk_percent': 95.0,
            'error_rate': 10.0,
            'response_time_ms': 5000
        }
        
        # Filas de dados (em memória)
        self.system_metrics_history = deque(maxlen=self.metrics_retention)
        self.service_status_history = deque(maxlen=self.metrics_retention)
        self.ai_usage_history = deque(maxlen=self.metrics_retention)
        
        # Serviços monitorados
        self.monitored_services = [
            'jgnext-backend',
            'nginx',
            'postgresql',
            'redis-server',
            'ollama'
        ]
        
        # Contadores de restart
        self.restart_counts = {}
        
        self.logger.info("📊 Monitor inteligente inicializado")
    
    def start_monitoring(self):
        """Inicia o monitoramento em thread separada"""
        
        if self.is_monitoring:
            self.logger.warning("⚠️ Monitoramento já ativo")
            return
        
        self.is_monitoring = True
        
        # Thread principal de monitoramento
        monitoring_thread = threading.Thread(target=self._monitoring_loop, daemon=True)
        monitoring_thread.start()
        
        # Thread de verificação de serviços
        service_thread = threading.Thread(target=self._service_monitoring_loop, daemon=True)
        service_thread.start()
        
        # Thread de monitoramento de IA
        ai_thread = threading.Thread(target=self._ai_monitoring_loop, daemon=True)
        ai_thread.start()
        
        self.logger.info("🚀 Monitoramento 24/7 iniciado")
    
    def stop_monitoring(self):
        """Para o monitoramento"""
        
        self.is_monitoring = False
        self.logger.info("⏹️ Monitoramento parado")
    
    def _monitoring_loop(self):
        """Loop principal de monitoramento do sistema"""
        
        while self.is_monitoring:
            try:
                # Coletar métricas do sistema
                metrics = self._collect_system_metrics()
                self.system_metrics_history.append(metrics)
                
                # Verificar thresholds e alertas
                self._check_system_alerts(metrics)
                
                # Salvar no banco a cada 5 minutos
                if len(self.system_metrics_history) % 5 == 0:
                    self._save_metrics_to_db()
                
                time.sleep(self.check_interval)
                
            except Exception as e:
                self.logger.error(f"❌ Erro no monitoramento: {e}")
                time.sleep(self.check_interval)
    
    def _service_monitoring_loop(self):
        """Loop de monitoramento de serviços"""
        
        while self.is_monitoring:
            try:
                service_statuses = []
                
                for service_name in self.monitored_services:
                    status = self._check_service_status(service_name)
                    service_statuses.append(status)
                    
                    # Auto-restart se necessário
                    if status.status == 'stopped' and self.auto_restart_enabled:
                        self._auto_restart_service(service_name)
                
                self.service_status_history.append({
                    'timestamp': datetime.utcnow(),
                    'services': service_statuses
                })
                
                time.sleep(self.check_interval * 2)  # Verificar serviços menos frequentemente
                
            except Exception as e:
                self.logger.error(f"❌ Erro no monitoramento de serviços: {e}")
                time.sleep(self.check_interval)
    
    def _ai_monitoring_loop(self):
        """Loop de monitoramento de uso de IA"""
        
        while self.is_monitoring:
            try:
                # Buscar métricas de IA de todos os tenants ativos
                ai_metrics = self._collect_ai_metrics()
                
                if ai_metrics:
                    self.ai_usage_history.append({
                        'timestamp': datetime.utcnow(),
                        'metrics': ai_metrics
                    })
                    
                    # Verificar alertas de créditos
                    self._check_ai_alerts(ai_metrics)
                
                time.sleep(self.check_interval * 3)  # Verificar IA menos frequentemente
                
            except Exception as e:
                self.logger.error(f"❌ Erro no monitoramento de IA: {e}")
                time.sleep(self.check_interval)
    
    def _collect_system_metrics(self) -> SystemMetrics:
        """Coleta métricas do sistema"""
        
        try:
            # CPU
            cpu_percent = psutil.cpu_percent(interval=1)
            
            # Memória
            memory = psutil.virtual_memory()
            memory_percent = memory.percent
            
            # Disco
            disk = psutil.disk_usage('/')
            disk_percent = disk.percent
            
            # Rede
            net_io = psutil.net_io_counters()
            network_sent = net_io.bytes_sent
            network_recv = net_io.bytes_recv
            
            # Conexões ativas
            connections = len(psutil.net_connections())
            
            # Load average (Linux/Unix)
            try:
                load_average = os.getloadavg()[0]
            except (OSError, AttributeError):
                load_average = cpu_percent / 100.0
            
            # Temperatura (se disponível)
            temperature = None
            try:
                temps = psutil.sensors_temperatures()
                if temps:
                    # Pegar primeira temperatura disponível
                    for name, entries in temps.items():
                        if entries:
                            temperature = entries[0].current
                            break
            except (OSError, AttributeError):
                pass
            
            return SystemMetrics(
                timestamp=datetime.utcnow(),
                cpu_percent=cpu_percent,
                memory_percent=memory_percent,
                disk_percent=disk_percent,
                network_sent=network_sent,
                network_recv=network_recv,
                active_connections=connections,
                load_average=load_average,
                temperature=temperature
            )
            
        except Exception as e:
            self.logger.error(f"❌ Erro ao coletar métricas: {e}")
            return SystemMetrics(
                timestamp=datetime.utcnow(),
                cpu_percent=0.0,
                memory_percent=0.0,
                disk_percent=0.0,
                network_sent=0,
                network_recv=0,
                active_connections=0,
                load_average=0.0
            )
    
    def _check_service_status(self, service_name: str) -> ServiceStatus:
        """Verifica status de um serviço"""
        
        try:
            # Tentar encontrar processo pelo nome
            processes = []
            for proc in psutil.process_iter(['pid', 'name', 'memory_info', 'cpu_percent', 'create_time']):
                try:
                    if service_name.lower() in proc.info['name'].lower():
                        processes.append(proc)
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    continue
            
            if processes:
                # Pegar processo principal (geralmente o primeiro)
                main_proc = processes[0]
                
                memory_mb = main_proc.info['memory_info'].rss / 1024 / 1024
                uptime = time.time() - main_proc.info['create_time']
                
                return ServiceStatus(
                    name=service_name,
                    status='running',
                    pid=main_proc.info['pid'],
                    memory_mb=memory_mb,
                    cpu_percent=main_proc.info['cpu_percent'] or 0.0,
                    restart_count=self.restart_counts.get(service_name, 0),
                    last_restart=None,
                    uptime_seconds=int(uptime)
                )
            else:
                return ServiceStatus(
                    name=service_name,
                    status='stopped',
                    pid=None,
                    memory_mb=0.0,
                    cpu_percent=0.0,
                    restart_count=self.restart_counts.get(service_name, 0),
                    last_restart=None,
                    uptime_seconds=0
                )
                
        except Exception as e:
            self.logger.error(f"❌ Erro ao verificar serviço {service_name}: {e}")
            return ServiceStatus(
                name=service_name,
                status='error',
                pid=None,
                memory_mb=0.0,
                cpu_percent=0.0,
                restart_count=self.restart_counts.get(service_name, 0),
                last_restart=None,
                uptime_seconds=0
            )
    
    def _auto_restart_service(self, service_name: str):
        """Reinicia automaticamente um serviço parado"""
        
        try:
            self.logger.warning(f"🔄 Tentando reiniciar serviço: {service_name}")
            
            # Comandos de restart para diferentes serviços
            restart_commands = {
                'jgnext-backend': ['python', 'app.py'],
                'nginx': ['sudo', 'systemctl', 'start', 'nginx'],
                'postgresql': ['sudo', 'systemctl', 'start', 'postgresql'],
                'redis-server': ['sudo', 'systemctl', 'start', 'redis'],
                'ollama': ['ollama', 'serve']
            }
            
            if service_name in restart_commands:
                cmd = restart_commands[service_name]
                
                # Executar comando de restart
                result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
                
                if result.returncode == 0:
                    # Incrementar contador de restarts
                    self.restart_counts[service_name] = self.restart_counts.get(service_name, 0) + 1
                    
                    self.logger.info(f"✅ Serviço {service_name} reiniciado com sucesso")
                    
                    # Salvar log de restart
                    self._log_service_restart(service_name, True, None)
                    
                    # Notificar admin
                    self._notify_service_restart(service_name, True)
                    
                else:
                    error_msg = result.stderr or "Erro desconhecido"
                    self.logger.error(f"❌ Falha ao reiniciar {service_name}: {error_msg}")
                    
                    # Salvar log de falha
                    self._log_service_restart(service_name, False, error_msg)
                    
                    # Notificar admin sobre falha
                    self._notify_service_restart(service_name, False, error_msg)
            
        except subprocess.TimeoutExpired:
            self.logger.error(f"❌ Timeout ao reiniciar {service_name}")
        except Exception as e:
            self.logger.error(f"❌ Erro ao reiniciar {service_name}: {e}")
    
    def _collect_ai_metrics(self) -> List[AIUsageMetrics]:
        """Coleta métricas de uso de IA por tenant"""
        
        try:
            metrics = []
            
            # Buscar tenants ativos
            tenants = db.session.execute("SELECT id FROM tenant WHERE status = 'active'").fetchall()
            
            for tenant_row in tenants:
                tenant_id = tenant_row[0]
                
                # Buscar dados de uso nas últimas horas
                usage_data = self._get_tenant_ai_usage(tenant_id)
                
                if usage_data:
                    metrics.append(AIUsageMetrics(
                        tenant_id=tenant_id,
                        tokens_used_hour=usage_data.get('tokens_hour', 0),
                        tokens_used_day=usage_data.get('tokens_day', 0),
                        credits_remaining=usage_data.get('credits', 0),
                        api_calls_hour=usage_data.get('calls_hour', 0),
                        avg_response_time_ms=usage_data.get('avg_response_time', 0.0),
                        error_rate_percent=usage_data.get('error_rate', 0.0),
                        provider=usage_data.get('provider', 'groq')
                    ))
            
            return metrics
            
        except Exception as e:
            self.logger.error(f"❌ Erro ao coletar métricas de IA: {e}")
            return []
    
    def _get_tenant_ai_usage(self, tenant_id: str) -> Dict:
        """Busca dados de uso de IA de um tenant"""
        
        try:
            # Buscar consumo da última hora
            one_hour_ago = datetime.utcnow() - timedelta(hours=1)
            one_day_ago = datetime.utcnow() - timedelta(days=1)
            
            # Tokens usados na última hora
            tokens_hour = db.session.execute("""
                SELECT COALESCE(SUM(tokens_used), 0) 
                FROM ai_credit_consumption 
                WHERE tenant_id = ? AND timestamp >= ?
            """, (tenant_id, one_hour_ago)).scalar() or 0
            
            # Tokens usados no último dia
            tokens_day = db.session.execute("""
                SELECT COALESCE(SUM(tokens_used), 0) 
                FROM ai_credit_consumption 
                WHERE tenant_id = ? AND timestamp >= ?
            """, (tenant_id, one_day_ago)).scalar() or 0
            
            # Créditos restantes
            credits = ai_credit_manager._get_tenant_credit_balance(tenant_id)
            
            # Chamadas na última hora (simulado)
            calls_hour = max(1, tokens_hour // 1000)  # Estimar chamadas
            
            return {
                'tokens_hour': tokens_hour,
                'tokens_day': tokens_day,
                'credits': credits,
                'calls_hour': calls_hour,
                'avg_response_time': 1500.0,  # ms (simulado)
                'error_rate': 0.5,  # % (simulado)
                'provider': 'groq'
            }
            
        except Exception as e:
            self.logger.error(f"❌ Erro ao buscar uso de IA: {e}")
            return {}
    
    def _check_system_alerts(self, metrics: SystemMetrics):
        """Verifica alertas de sistema"""
        
        alerts = []
        
        # CPU alto
        if metrics.cpu_percent > self.alert_thresholds['cpu_percent']:
            alerts.append({
                'type': 'cpu_high',
                'severity': 'warning',
                'message': f'CPU alto: {metrics.cpu_percent:.1f}%',
                'value': metrics.cpu_percent
            })
        
        # Memória alta
        if metrics.memory_percent > self.alert_thresholds['memory_percent']:
            alerts.append({
                'type': 'memory_high',
                'severity': 'critical',
                'message': f'Memória alta: {metrics.memory_percent:.1f}%',
                'value': metrics.memory_percent
            })
        
        # Disco cheio
        if metrics.disk_percent > self.alert_thresholds['disk_percent']:
            alerts.append({
                'type': 'disk_full',
                'severity': 'critical',
                'message': f'Disco cheio: {metrics.disk_percent:.1f}%',
                'value': metrics.disk_percent
            })
        
        # Salvar alertas
        for alert in alerts:
            self._save_alert(alert)
    
    def _check_ai_alerts(self, ai_metrics: List[AIUsageMetrics]):
        """Verifica alertas relacionados à IA"""
        
        for metrics in ai_metrics:
            # Créditos baixos
            if metrics.credits_remaining < 100:
                self._save_alert({
                    'type': 'credits_low',
                    'severity': 'warning',
                    'message': f'Créditos baixos: {metrics.tenant_id} - {metrics.credits_remaining}',
                    'tenant_id': metrics.tenant_id,
                    'value': metrics.credits_remaining
                })
            
            # Taxa de erro alta
            if metrics.error_rate_percent > self.alert_thresholds['error_rate']:
                self._save_alert({
                    'type': 'ai_error_rate_high',
                    'severity': 'warning',
                    'message': f'Taxa de erro alta: {metrics.tenant_id} - {metrics.error_rate_percent:.1f}%',
                    'tenant_id': metrics.tenant_id,
                    'value': metrics.error_rate_percent
                })
    
    def _save_alert(self, alert: Dict):
        """Salva alerta no banco"""
        
        try:
            # Criar tabela se não existir
            db.session.execute("""
                CREATE TABLE IF NOT EXISTS system_alerts (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    type VARCHAR(50) NOT NULL,
                    severity VARCHAR(20) NOT NULL,
                    message TEXT NOT NULL,
                    tenant_id VARCHAR(64),
                    value FLOAT,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                    resolved BOOLEAN DEFAULT FALSE
                )
            """)
            
            # Inserir alerta
            db.session.execute("""
                INSERT INTO system_alerts (type, severity, message, tenant_id, value)
                VALUES (?, ?, ?, ?, ?)
            """, (
                alert['type'],
                alert['severity'], 
                alert['message'],
                alert.get('tenant_id'),
                alert.get('value')
            ))
            
            db.session.commit()
            
            # Log do alerta
            severity_icon = '🚨' if alert['severity'] == 'critical' else '⚠️'
            self.logger.warning(f"{severity_icon} ALERTA: {alert['message']}")
            
        except Exception as e:
            self.logger.error(f"❌ Erro ao salvar alerta: {e}")
    
    def _save_metrics_to_db(self):
        """Salva métricas no banco de dados"""
        
        try:
            # Criar tabela se não existir
            db.session.execute("""
                CREATE TABLE IF NOT EXISTS system_metrics (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp DATETIME NOT NULL,
                    cpu_percent FLOAT NOT NULL,
                    memory_percent FLOAT NOT NULL,
                    disk_percent FLOAT NOT NULL,
                    network_sent BIGINT NOT NULL,
                    network_recv BIGINT NOT NULL,
                    active_connections INTEGER NOT NULL,
                    load_average FLOAT NOT NULL,
                    temperature FLOAT
                )
            """)
            
            # Inserir últimas métricas
            if self.system_metrics_history:
                latest = self.system_metrics_history[-1]
                
                db.session.execute("""
                    INSERT INTO system_metrics 
                    (timestamp, cpu_percent, memory_percent, disk_percent,
                     network_sent, network_recv, active_connections, load_average, temperature)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    latest.timestamp,
                    latest.cpu_percent,
                    latest.memory_percent,
                    latest.disk_percent,
                    latest.network_sent,
                    latest.network_recv,
                    latest.active_connections,
                    latest.load_average,
                    latest.temperature
                ))
                
                db.session.commit()
                
        except Exception as e:
            self.logger.error(f"❌ Erro ao salvar métricas: {e}")
    
    def _log_service_restart(self, service_name: str, success: bool, error_msg: str = None):
        """Registra restart de serviço"""
        
        try:
            # Criar tabela se não existir
            db.session.execute("""
                CREATE TABLE IF NOT EXISTS service_restarts (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    service_name VARCHAR(50) NOT NULL,
                    success BOOLEAN NOT NULL,
                    error_message TEXT,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Inserir log
            db.session.execute("""
                INSERT INTO service_restarts (service_name, success, error_message)
                VALUES (?, ?, ?)
            """, (service_name, success, error_msg))
            
            db.session.commit()
            
        except Exception as e:
            self.logger.error(f"❌ Erro ao logar restart: {e}")
    
    def _notify_service_restart(self, service_name: str, success: bool, error_msg: str = None):
        """Notifica admin sobre restart de serviço"""
        
        try:
            status = "✅ SUCESSO" if success else "❌ FALHA"
            message = f"Restart {status}: {service_name}"
            
            if not success and error_msg:
                message += f" - Erro: {error_msg}"
            
            # Salvar notificação
            db.session.execute("""
                INSERT INTO admin_alerts (alert_type, message, severity, created_at)
                VALUES (?, ?, ?, ?)
            """, (
                'service_restart',
                message,
                'low' if success else 'high',
                datetime.utcnow()
            ))
            
            db.session.commit()
            
        except Exception as e:
            self.logger.error(f"❌ Erro ao notificar restart: {e}")
    
    def get_dashboard_data(self) -> Dict:
        """Retorna dados para o dashboard de monitoramento"""
        
        try:
            # Métricas atuais
            current_metrics = self.system_metrics_history[-1] if self.system_metrics_history else None
            
            # Status dos serviços
            current_services = self.service_status_history[-1] if self.service_status_history else None
            
            # Métricas de IA
            current_ai = self.ai_usage_history[-1] if self.ai_usage_history else None
            
            # Alertas recentes
            recent_alerts = db.session.execute("""
                SELECT type, severity, message, created_at
                FROM system_alerts 
                WHERE created_at >= ? AND resolved = FALSE
                ORDER BY created_at DESC LIMIT 10
            """, (datetime.utcnow() - timedelta(hours=24),)).fetchall()
            
            return {
                'timestamp': datetime.utcnow().isoformat(),
                'system': asdict(current_metrics) if current_metrics else None,
                'services': [asdict(svc) for svc in current_services['services']] if current_services else [],
                'ai_usage': [asdict(ai) for ai in current_ai['metrics']] if current_ai else [],
                'alerts': [
                    {
                        'type': alert[0],
                        'severity': alert[1],
                        'message': alert[2],
                        'created_at': alert[3]
                    }
                    for alert in recent_alerts
                ],
                'monitoring_status': {
                    'active': self.is_monitoring,
                    'uptime_hours': self._get_monitor_uptime(),
                    'auto_restart_enabled': self.auto_restart_enabled
                }
            }
            
        except Exception as e:
            self.logger.error(f"❌ Erro ao gerar dados do dashboard: {e}")
            return {
                'timestamp': datetime.utcnow().isoformat(),
                'error': str(e)
            }
    
    def _get_monitor_uptime(self) -> float:
        """Calcula uptime do monitor"""
        
        # Simplificado - retornar uptime do processo Python
        try:
            process = psutil.Process()
            uptime_seconds = time.time() - process.create_time()
            return round(uptime_seconds / 3600, 2)  # Horas
        except Exception:
            return 0.0

# Instância global do monitor
intelligent_monitor = IntelligentMonitor()

def start_monitoring():
    """Função para iniciar o monitoramento"""
    intelligent_monitor.start_monitoring()

def get_monitoring_dashboard():
    """Função para obter dados do dashboard"""
    return intelligent_monitor.get_dashboard_data()
