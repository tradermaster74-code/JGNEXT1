"""
🔗 JGNEXT - Sistema WebSocket para Tempo Real
Conexões em tempo real para o cockpit dashboard
"""

from flask import Flask, request
from flask_socketio import SocketIO, emit, join_room, leave_room
import json
import threading
import time
from datetime import datetime
from typing import Dict, Any
import psutil

class CockpitWebSocket:
    def __init__(self, app: Flask):
        """Inicializa o sistema WebSocket"""
        self.app = app
        self.socketio = SocketIO(
            app, 
            cors_allowed_origins="*",
            async_mode='threading'
        )
        self.active_connections = {}
        self.monitoring_thread = None
        self.is_monitoring = False
        
        self.setup_event_handlers()
        self.start_monitoring()
    
    def setup_event_handlers(self):
        """Configura handlers dos eventos WebSocket"""
        
        @self.socketio.on('connect')
        def handle_connect():
            print(f"🔗 Cliente conectado: {request.sid}")
            self.active_connections[request.sid] = {
                'connected_at': datetime.utcnow(),
                'user_agent': request.headers.get('User-Agent', ''),
                'ip': request.remote_addr
            }
            
            # Enviar dados iniciais
            emit('connection_established', {
                'status': 'connected',
                'server_time': datetime.utcnow().isoformat(),
                'connection_id': request.sid
            })
            
            # Entrar na sala do cockpit
            join_room('cockpit_dashboard')
            
        @self.socketio.on('disconnect')
        def handle_disconnect():
            print(f"🔌 Cliente desconectado: {request.sid}")
            if request.sid in self.active_connections:
                del self.active_connections[request.sid]
                
        @self.socketio.on('join_agent_room')
        def handle_join_agent_room(data):
            """Cliente quer receber updates de um agente específico"""
            agent_id = data.get('agent_id')
            if agent_id:
                room_name = f"agent_{agent_id}"
                join_room(room_name)
                emit('joined_agent_room', {'agent_id': agent_id, 'room': room_name})
                
        @self.socketio.on('leave_agent_room')
        def handle_leave_agent_room(data):
            """Cliente quer parar de receber updates de um agente"""
            agent_id = data.get('agent_id')
            if agent_id:
                room_name = f"agent_{agent_id}"
                leave_room(room_name)
                emit('left_agent_room', {'agent_id': agent_id, 'room': room_name})
                
        @self.socketio.on('request_metrics_update')
        def handle_metrics_request():
            """Cliente solicita atualização de métricas"""
            metrics = self.get_current_metrics()
            emit('metrics_update', metrics)
            
        @self.socketio.on('send_agent_message')
        def handle_agent_message(data):
            """Processar mensagem para agente via WebSocket"""
            agent_id = data.get('agent_id')
            message = data.get('message')
            
            if agent_id and message:
                # Aqui você integraria com o sistema de agentes
                response = self.process_agent_message_ws(agent_id, message)
                
                emit('agent_response', {
                    'agent_id': agent_id,
                    'original_message': message,
                    'response': response,
                    'timestamp': datetime.utcnow().isoformat()
                })
    
    def start_monitoring(self):
        """Inicia thread de monitoramento em tempo real"""
        if not self.is_monitoring:
            self.is_monitoring = True
            self.monitoring_thread = threading.Thread(target=self._monitoring_loop)
            self.monitoring_thread.daemon = True
            self.monitoring_thread.start()
            print("📊 Monitoramento em tempo real iniciado")
    
    def _monitoring_loop(self):
        """Loop principal de monitoramento"""
        while self.is_monitoring:
            try:
                # Coletar métricas
                metrics = self.get_current_metrics()
                
                # Enviar para todos os clientes conectados
                self.socketio.emit('metrics_update', metrics, room='cockpit_dashboard')
                
                # Verificar alertas
                alerts = self.check_system_alerts()
                if alerts:
                    for alert in alerts:
                        self.socketio.emit('new_alert', alert, room='cockpit_dashboard')
                
                # Aguardar antes da próxima atualização
                time.sleep(5)  # Atualizar a cada 5 segundos
                
            except Exception as e:
                print(f"❌ Erro no monitoramento: {e}")
                time.sleep(10)  # Aguardar mais tempo em caso de erro
    
    def get_current_metrics(self) -> Dict[str, Any]:
        """Obtém métricas atuais do sistema"""
        try:
            cpu_usage = psutil.cpu_percent(interval=0.1)
            memory = psutil.virtual_memory()
            disk = psutil.disk_usage('/')
            
            # Métricas de rede
            network = psutil.net_io_counters()
            
            return {
                'timestamp': datetime.utcnow().isoformat(),
                'system': {
                    'cpu_usage': cpu_usage,
                    'memory_usage': memory.percent,
                    'memory_total': memory.total,
                    'memory_available': memory.available,
                    'disk_usage': (disk.used / disk.total) * 100,
                    'disk_free': disk.free,
                    'disk_total': disk.total,
                    'network_sent': network.bytes_sent,
                    'network_recv': network.bytes_recv
                },
                'connections': {
                    'active_websockets': len(self.active_connections),
                    'total_connections': len(self.active_connections)
                }
            }
        except Exception as e:
            return {
                'error': str(e),
                'timestamp': datetime.utcnow().isoformat()
            }
    
    def check_system_alerts(self) -> list:
        """Verifica alertas do sistema"""
        alerts = []
        
        try:
            # Verificar CPU
            cpu_usage = psutil.cpu_percent()
            if cpu_usage > 80:
                alerts.append({
                    'id': f'cpu_{int(time.time())}',
                    'level': 'warning' if cpu_usage < 90 else 'critical',
                    'message': f'Alto uso de CPU: {cpu_usage:.1f}%',
                    'timestamp': datetime.utcnow().isoformat(),
                    'type': 'system'
                })
            
            # Verificar memória
            memory = psutil.virtual_memory()
            if memory.percent > 85:
                alerts.append({
                    'id': f'memory_{int(time.time())}',
                    'level': 'warning' if memory.percent < 95 else 'critical',
                    'message': f'Alto uso de memória: {memory.percent:.1f}%',
                    'timestamp': datetime.utcnow().isoformat(),
                    'type': 'system'
                })
            
            # Verificar disco
            disk = psutil.disk_usage('/')
            disk_usage = (disk.used / disk.total) * 100
            if disk_usage > 90:
                alerts.append({
                    'id': f'disk_{int(time.time())}',
                    'level': 'warning' if disk_usage < 95 else 'critical',
                    'message': f'Pouco espaço em disco: {disk_usage:.1f}% usado',
                    'timestamp': datetime.utcnow().isoformat(),
                    'type': 'system'
                })
                
        except Exception as e:
            alerts.append({
                'id': f'error_{int(time.time())}',
                'level': 'error',
                'message': f'Erro na verificação de alertas: {str(e)}',
                'timestamp': datetime.utcnow().isoformat(),
                'type': 'system'
            })
        
        return alerts
    
    def process_agent_message_ws(self, agent_id: int, message: str) -> str:
        """Processa mensagem de agente via WebSocket"""
        try:
            # Aqui você integraria com seus serviços de IA
            # Por enquanto, retorna uma resposta simulada
            agent_names = {
                1: 'Gabriel Silva',
                2: 'Humberto Silva',
                3: 'Luna Salles',
                4: 'Iris Mendel',
                5: 'Diego Martins',
                6: 'Valen Torres'
            }
            
            agent_name = agent_names.get(agent_id, 'Agente')
            return f"{agent_name} processou sua mensagem: '{message}'. Resposta em tempo real via WebSocket!"
            
        except Exception as e:
            return f"Erro ao processar mensagem: {str(e)}"
    
    def broadcast_agent_update(self, agent_id: int, status: str, data: Dict[str, Any] = None):
        """Envia atualização de agente para todos os clientes"""
        update_data = {
            'agent_id': agent_id,
            'status': status,
            'timestamp': datetime.utcnow().isoformat(),
            'data': data or {}
        }
        
        self.socketio.emit('agent_status_update', update_data, room='cockpit_dashboard')
        self.socketio.emit('agent_status_update', update_data, room=f'agent_{agent_id}')
    
    def broadcast_system_notification(self, message: str, level: str = 'info'):
        """Envia notificação do sistema para todos os clientes"""
        notification = {
            'message': message,
            'level': level,
            'timestamp': datetime.utcnow().isoformat(),
            'type': 'system_notification'
        }
        
        self.socketio.emit('system_notification', notification, room='cockpit_dashboard')
    
    def send_custom_alert(self, alert_data: Dict[str, Any]):
        """Envia alerta customizado"""
        alert = {
            **alert_data,
            'timestamp': datetime.utcnow().isoformat(),
            'id': f'custom_{int(time.time())}'
        }
        
        self.socketio.emit('new_alert', alert, room='cockpit_dashboard')
    
    def get_connection_stats(self) -> Dict[str, Any]:
        """Retorna estatísticas das conexões"""
        return {
            'active_connections': len(self.active_connections),
            'connections_detail': self.active_connections,
            'monitoring_active': self.is_monitoring,
            'uptime': datetime.utcnow().isoformat()
        }
    
    def stop_monitoring(self):
        """Para o monitoramento"""
        self.is_monitoring = False
        if self.monitoring_thread:
            self.monitoring_thread.join(timeout=5)
        print("📊 Monitoramento em tempo real parado")

# Função para configurar WebSocket na aplicação
def setup_websocket(app: Flask) -> CockpitWebSocket:
    """Configura WebSocket na aplicação Flask"""
    return CockpitWebSocket(app)
