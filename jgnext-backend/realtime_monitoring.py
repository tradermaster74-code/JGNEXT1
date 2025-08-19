# -*- coding: utf-8 -*-
"""
JGNEXT REAL-TIME SECURITY MONITORING
====================================
Sistema de monitoramento de segurança em tempo real com dashboards e alertas
"""

import asyncio
import websockets
import json
import psutil
import sqlite3
import time
import threading
from datetime import datetime, timedelta
from collections import defaultdict, deque
import geoip2.database
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from matplotlib.animation import FuncAnimation
import numpy as np

class SecurityMetricsCollector:
    """Coletor de métricas de segurança"""
    
    def __init__(self):
        self.metrics = {
            "requests_per_minute": deque(maxlen=60),
            "blocked_ips": set(),
            "failed_logins": deque(maxlen=100),
            "file_scans": deque(maxlen=50),
            "threats_detected": deque(maxlen=50),
            "system_resources": deque(maxlen=30),
            "geo_attacks": defaultdict(int),
            "attack_patterns": defaultdict(int)
        }
        
        self.alerts = deque(maxlen=100)
        self.active_connections = set()
        self.collecting = False
        
        # Inicializar banco de métricas
        self._init_metrics_db()
        
        # Carregar base de dados geográfica (se disponível)
        try:
            self.geoip_reader = geoip2.database.Reader('GeoLite2-City.mmdb')
        except:
            self.geoip_reader = None
    
    def _init_metrics_db(self):
        """Inicializa banco de métricas"""
        conn = sqlite3.connect('security_metrics.db')
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS security_events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                event_type TEXT NOT NULL,
                source_ip TEXT,
                severity TEXT,
                details TEXT,
                geo_country TEXT,
                geo_city TEXT
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS system_metrics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                cpu_usage REAL,
                memory_usage REAL,
                disk_usage REAL,
                network_connections INTEGER,
                active_sessions INTEGER
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS threat_intelligence (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ip_address TEXT UNIQUE,
                threat_level INTEGER,
                last_seen DATETIME,
                attack_count INTEGER,
                attack_types TEXT,
                geo_location TEXT
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def start_collection(self):
        """Inicia coleta de métricas"""
        self.collecting = True
        
        # Thread para coleta de métricas do sistema
        system_thread = threading.Thread(target=self._collect_system_metrics)
        system_thread.daemon = True
        system_thread.start()
        
        # Thread para análise de logs
        log_thread = threading.Thread(target=self._analyze_logs)
        log_thread.daemon = True
        log_thread.start()
        
        print("📊 Coleta de métricas iniciada")
    
    def stop_collection(self):
        """Para coleta de métricas"""
        self.collecting = False
    
    def _collect_system_metrics(self):
        """Coleta métricas do sistema"""
        while self.collecting:
            try:
                # Métricas do sistema
                cpu_usage = psutil.cpu_percent(interval=1)
                memory = psutil.virtual_memory()
                disk = psutil.disk_usage('/')
                connections = len(psutil.net_connections())
                
                system_metric = {
                    "timestamp": datetime.now().isoformat(),
                    "cpu_usage": cpu_usage,
                    "memory_usage": memory.percent,
                    "disk_usage": (disk.used / disk.total) * 100,
                    "network_connections": connections,
                    "active_sessions": len(self.active_connections)
                }
                
                self.metrics["system_resources"].append(system_metric)
                
                # Salvar no banco
                self._save_system_metrics(system_metric)
                
                # Detectar anomalias
                self._detect_resource_anomalies(system_metric)
                
                time.sleep(60)  # Coletar a cada minuto
                
            except Exception as e:
                print(f"Erro na coleta de métricas: {e}")
                time.sleep(60)
    
    def _analyze_logs(self):
        """Analisa logs em tempo real"""
        while self.collecting:
            try:
                # Simular análise de logs de acesso
                # Em produção, analisaria logs reais do Apache/Nginx
                
                # Detectar padrões suspeitos
                self._detect_attack_patterns()
                
                time.sleep(30)  # Analisar a cada 30 segundos
                
            except Exception as e:
                print(f"Erro na análise de logs: {e}")
                time.sleep(30)
    
    def record_security_event(self, event_type: str, source_ip: str = None, 
                            severity: str = "medium", details: dict = None):
        """Registra evento de segurança"""
        
        event = {
            "timestamp": datetime.now().isoformat(),
            "event_type": event_type,
            "source_ip": source_ip,
            "severity": severity,
            "details": details or {}
        }
        
        # Adicionar informações geográficas
        if source_ip and self.geoip_reader:
            try:
                response = self.geoip_reader.city(source_ip)
                event["geo_country"] = response.country.name
                event["geo_city"] = response.city.name
            except:
                event["geo_country"] = "Unknown"
                event["geo_city"] = "Unknown"
        
        # Salvar no banco
        self._save_security_event(event)
        
        # Atualizar métricas em tempo real
        if event_type == "blocked_request":
            self.metrics["blocked_ips"].add(source_ip)
        elif event_type == "failed_login":
            self.metrics["failed_logins"].append(event)
        elif event_type == "file_scan":
            self.metrics["file_scans"].append(event)
        elif event_type == "threat_detected":
            self.metrics["threats_detected"].append(event)
        
        # Contar ataques por país
        if source_ip and event.get("geo_country"):
            self.metrics["geo_attacks"][event["geo_country"]] += 1
        
        # Padrões de ataque
        self.metrics["attack_patterns"][event_type] += 1
        
        # Gerar alerta se necessário
        if severity in ["high", "critical"]:
            self._generate_alert(event)
        
        return event
    
    def _save_security_event(self, event):
        """Salva evento no banco"""
        conn = sqlite3.connect('security_metrics.db')
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO security_events 
            (event_type, source_ip, severity, details, geo_country, geo_city)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (
            event["event_type"],
            event.get("source_ip"),
            event["severity"],
            json.dumps(event["details"]),
            event.get("geo_country"),
            event.get("geo_city")
        ))
        
        conn.commit()
        conn.close()
    
    def _save_system_metrics(self, metric):
        """Salva métricas do sistema"""
        conn = sqlite3.connect('security_metrics.db')
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO system_metrics 
            (cpu_usage, memory_usage, disk_usage, network_connections, active_sessions)
            VALUES (?, ?, ?, ?, ?)
        ''', (
            metric["cpu_usage"],
            metric["memory_usage"],
            metric["disk_usage"],
            metric["network_connections"],
            metric["active_sessions"]
        ))
        
        conn.commit()
        conn.close()
    
    def _detect_resource_anomalies(self, metric):
        """Detecta anomalias nos recursos do sistema"""
        
        # CPU alto
        if metric["cpu_usage"] > 90:
            self._generate_alert({
                "type": "high_cpu_usage",
                "value": metric["cpu_usage"],
                "threshold": 90,
                "severity": "high"
            })
        
        # Memória alta
        if metric["memory_usage"] > 90:
            self._generate_alert({
                "type": "high_memory_usage",
                "value": metric["memory_usage"],
                "threshold": 90,
                "severity": "high"
            })
        
        # Muitas conexões
        if metric["network_connections"] > 1000:
            self._generate_alert({
                "type": "excessive_connections",
                "value": metric["network_connections"],
                "threshold": 1000,
                "severity": "medium"
            })
    
    def _detect_attack_patterns(self):
        """Detecta padrões de ataque"""
        
        # Analisar últimos 5 minutos de eventos
        recent_events = []
        conn = sqlite3.connect('security_metrics.db')
        cursor = conn.cursor()
        
        five_minutes_ago = datetime.now() - timedelta(minutes=5)
        cursor.execute('''
            SELECT * FROM security_events 
            WHERE timestamp > ? 
            ORDER BY timestamp DESC
        ''', (five_minutes_ago.isoformat(),))
        
        recent_events = cursor.fetchall()
        conn.close()
        
        # Detectar ataques DDoS
        ip_counts = defaultdict(int)
        for event in recent_events:
            if event[2]:  # source_ip
                ip_counts[event[2]] += 1
        
        for ip, count in ip_counts.items():
            if count > 50:  # Mais de 50 requests em 5 minutos
                self._generate_alert({
                    "type": "potential_ddos",
                    "source_ip": ip,
                    "request_count": count,
                    "timeframe": "5 minutes",
                    "severity": "high"
                })
    
    def _generate_alert(self, alert_data):
        """Gera alerta de segurança"""
        alert = {
            "id": f"ALERT-{int(time.time())}",
            "timestamp": datetime.now().isoformat(),
            "data": alert_data
        }
        
        self.alerts.append(alert)
        print(f"🚨 ALERTA: {alert['data']['type']}")
    
    def get_dashboard_data(self):
        """Retorna dados para dashboard"""
        
        # Estatísticas recentes
        stats = {
            "total_blocked_ips": len(self.metrics["blocked_ips"]),
            "failed_logins_last_hour": len([
                event for event in self.metrics["failed_logins"]
                if datetime.fromisoformat(event["timestamp"]) > datetime.now() - timedelta(hours=1)
            ]),
            "files_scanned_today": len([
                event for event in self.metrics["file_scans"]
                if datetime.fromisoformat(event["timestamp"]).date() == datetime.now().date()
            ]),
            "threats_detected_today": len([
                event for event in self.metrics["threats_detected"]
                if datetime.fromisoformat(event["timestamp"]).date() == datetime.now().date()
            ]),
            "active_alerts": len([
                alert for alert in self.alerts
                if datetime.fromisoformat(alert["timestamp"]) > datetime.now() - timedelta(hours=1)
            ])
        }
        
        # Métricas do sistema (última)
        system_metrics = list(self.metrics["system_resources"])[-1] if self.metrics["system_resources"] else {}
        
        # Top países atacantes
        top_countries = dict(sorted(
            self.metrics["geo_attacks"].items(),
            key=lambda x: x[1],
            reverse=True
        )[:10])
        
        # Padrões de ataque
        attack_patterns = dict(self.metrics["attack_patterns"])
        
        # Alertas recentes
        recent_alerts = list(self.alerts)[-10:]
        
        return {
            "stats": stats,
            "system_metrics": system_metrics,
            "top_countries": top_countries,
            "attack_patterns": attack_patterns,
            "recent_alerts": recent_alerts,
            "timestamp": datetime.now().isoformat()
        }

class SecurityDashboardServer:
    """Servidor WebSocket para dashboard em tempo real"""
    
    def __init__(self, metrics_collector: SecurityMetricsCollector):
        self.metrics_collector = metrics_collector
        self.connected_clients = set()
        self.server_running = False
    
    async def register_client(self, websocket, path):
        """Registra cliente WebSocket"""
        self.connected_clients.add(websocket)
        print(f"📱 Cliente conectado ao dashboard: {websocket.remote_address}")
        
        try:
            # Enviar dados iniciais
            dashboard_data = self.metrics_collector.get_dashboard_data()
            await websocket.send(json.dumps(dashboard_data))
            
            # Manter conexão viva
            await websocket.wait_closed()
        finally:
            self.connected_clients.remove(websocket)
            print(f"📱 Cliente desconectado: {websocket.remote_address}")
    
    async def broadcast_updates(self):
        """Transmite atualizações para todos os clientes"""
        while self.server_running:
            if self.connected_clients:
                dashboard_data = self.metrics_collector.get_dashboard_data()
                message = json.dumps(dashboard_data)
                
                # Enviar para todos os clientes conectados
                disconnected_clients = set()
                for client in self.connected_clients:
                    try:
                        await client.send(message)
                    except websockets.exceptions.ConnectionClosed:
                        disconnected_clients.add(client)
                
                # Remover clientes desconectados
                self.connected_clients -= disconnected_clients
            
            await asyncio.sleep(5)  # Atualizar a cada 5 segundos
    
    def start_server(self, host="localhost", port=8765):
        """Inicia servidor WebSocket"""
        self.server_running = True
        
        # Iniciar servidor WebSocket
        start_server = websockets.serve(self.register_client, host, port)
        
        # Iniciar loop de atualizações
        async def run_server():
            await asyncio.gather(
                start_server,
                self.broadcast_updates()
            )
        
        print(f"🌐 Dashboard WebSocket iniciado em ws://{host}:{port}")
        asyncio.run(run_server())

def create_security_dashboard_html():
    """Cria dashboard HTML com visualizações em tempo real"""
    
    dashboard_html = """
<!DOCTYPE html>
<html>
<head>
    <title>JGNEXT Security Monitoring Dashboard</title>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { 
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; 
            background: linear-gradient(135deg, #1e3c72 0%, #2a5298 100%);
            color: #fff; 
            overflow-x: hidden;
        }
        .container { max-width: 1400px; margin: 0 auto; padding: 20px; }
        .header { 
            text-align: center; 
            margin-bottom: 30px; 
            padding: 20px;
            background: rgba(255,255,255,0.1);
            border-radius: 15px;
            backdrop-filter: blur(10px);
        }
        .status-indicator { 
            display: inline-block; 
            width: 12px; 
            height: 12px; 
            border-radius: 50%; 
            background: #00ff00; 
            margin-right: 10px;
            animation: pulse 2s infinite;
        }
        @keyframes pulse {
            0% { transform: scale(1); opacity: 1; }
            50% { transform: scale(1.1); opacity: 0.7; }
            100% { transform: scale(1); opacity: 1; }
        }
        .stats-grid { 
            display: grid; 
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); 
            gap: 20px; 
            margin-bottom: 30px;
        }
        .stat-card { 
            background: rgba(255,255,255,0.1); 
            border-radius: 15px; 
            padding: 25px; 
            text-align: center;
            backdrop-filter: blur(10px);
            border: 1px solid rgba(255,255,255,0.2);
            transition: transform 0.3s ease;
        }
        .stat-card:hover { transform: translateY(-5px); }
        .stat-value { 
            font-size: 2.5em; 
            font-weight: bold; 
            margin-bottom: 10px;
            background: linear-gradient(45deg, #fff, #00ff00);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }
        .stat-label { font-size: 0.9em; opacity: 0.8; }
        .charts-grid { 
            display: grid; 
            grid-template-columns: 1fr 1fr; 
            gap: 30px; 
            margin-bottom: 30px;
        }
        .chart-container { 
            background: rgba(255,255,255,0.1); 
            border-radius: 15px; 
            padding: 20px;
            backdrop-filter: blur(10px);
        }
        .alerts-section { 
            background: rgba(255,255,255,0.1); 
            border-radius: 15px; 
            padding: 20px;
            backdrop-filter: blur(10px);
        }
        .alert-item { 
            background: rgba(255,0,0,0.2); 
            margin: 10px 0; 
            padding: 15px; 
            border-radius: 10px;
            border-left: 4px solid #ff0000;
            animation: slideIn 0.5s ease;
        }
        @keyframes slideIn {
            from { transform: translateX(-100%); opacity: 0; }
            to { transform: translateX(0); opacity: 1; }
        }
        .threat-map { 
            background: rgba(255,255,255,0.1); 
            border-radius: 15px; 
            padding: 20px;
            margin-top: 20px;
            backdrop-filter: blur(10px);
        }
        .country-threat { 
            display: flex; 
            justify-content: space-between; 
            margin: 10px 0; 
            padding: 10px;
            background: rgba(255,255,255,0.05);
            border-radius: 8px;
        }
        .connection-status {
            position: fixed;
            top: 20px;
            right: 20px;
            padding: 10px 15px;
            border-radius: 25px;
            background: rgba(0,255,0,0.2);
            border: 1px solid #00ff00;
        }
        .offline { background: rgba(255,0,0,0.2) !important; border-color: #ff0000 !important; }
    </style>
</head>
<body>
    <div class="connection-status" id="connectionStatus">
        <span class="status-indicator"></span>
        <span id="statusText">Conectado</span>
    </div>
    
    <div class="container">
        <div class="header">
            <h1>🛡️ JGNEXT Security Monitoring</h1>
            <p>Dashboard de Monitoramento de Segurança em Tempo Real</p>
            <p><small>Última atualização: <span id="lastUpdate">--</span></small></p>
        </div>
        
        <div class="stats-grid">
            <div class="stat-card">
                <div class="stat-value" id="blockedIps">0</div>
                <div class="stat-label">IPs Bloqueados</div>
            </div>
            <div class="stat-card">
                <div class="stat-value" id="failedLogins">0</div>
                <div class="stat-label">Logins Falhos (1h)</div>
            </div>
            <div class="stat-card">
                <div class="stat-value" id="filesScanned">0</div>
                <div class="stat-label">Arquivos Verificados</div>
            </div>
            <div class="stat-card">
                <div class="stat-value" id="threatsDetected">0</div>
                <div class="stat-label">Ameaças Detectadas</div>
            </div>
            <div class="stat-card">
                <div class="stat-value" id="activeAlerts">0</div>
                <div class="stat-label">Alertas Ativos</div>
            </div>
        </div>
        
        <div class="charts-grid">
            <div class="chart-container">
                <h3>📊 Recursos do Sistema</h3>
                <canvas id="systemChart"></canvas>
            </div>
            <div class="chart-container">
                <h3>🎯 Padrões de Ataque</h3>
                <canvas id="attackChart"></canvas>
            </div>
        </div>
        
        <div class="threat-map">
            <h3>🌍 Ameaças por País</h3>
            <div id="countryThreats"></div>
        </div>
        
        <div class="alerts-section">
            <h3>🚨 Alertas Recentes</h3>
            <div id="alertsList"></div>
        </div>
    </div>
    
    <script>
        // Configuração WebSocket
        let socket;
        let systemChart, attackChart;
        
        function connectWebSocket() {
            socket = new WebSocket('ws://localhost:8765');
            
            socket.onopen = function(event) {
                console.log('Conectado ao servidor WebSocket');
                updateConnectionStatus(true);
            };
            
            socket.onmessage = function(event) {
                const data = JSON.parse(event.data);
                updateDashboard(data);
            };
            
            socket.onclose = function(event) {
                console.log('Conexão WebSocket fechada');
                updateConnectionStatus(false);
                // Tentar reconectar após 5 segundos
                setTimeout(connectWebSocket, 5000);
            };
            
            socket.onerror = function(error) {
                console.error('Erro WebSocket:', error);
                updateConnectionStatus(false);
            };
        }
        
        function updateConnectionStatus(connected) {
            const statusEl = document.getElementById('connectionStatus');
            const statusText = document.getElementById('statusText');
            
            if (connected) {
                statusEl.classList.remove('offline');
                statusText.textContent = 'Conectado';
            } else {
                statusEl.classList.add('offline');
                statusText.textContent = 'Desconectado';
            }
        }
        
        function updateDashboard(data) {
            // Atualizar estatísticas
            document.getElementById('blockedIps').textContent = data.stats.total_blocked_ips || 0;
            document.getElementById('failedLogins').textContent = data.stats.failed_logins_last_hour || 0;
            document.getElementById('filesScanned').textContent = data.stats.files_scanned_today || 0;
            document.getElementById('threatsDetected').textContent = data.stats.threats_detected_today || 0;
            document.getElementById('activeAlerts').textContent = data.stats.active_alerts || 0;
            
            // Atualizar timestamp
            const now = new Date();
            document.getElementById('lastUpdate').textContent = now.toLocaleTimeString();
            
            // Atualizar gráficos
            updateSystemChart(data.system_metrics);
            updateAttackChart(data.attack_patterns);
            
            // Atualizar mapa de ameaças
            updateThreatMap(data.top_countries);
            
            // Atualizar alertas
            updateAlerts(data.recent_alerts);
        }
        
        function updateSystemChart(metrics) {
            if (!systemChart) {
                const ctx = document.getElementById('systemChart').getContext('2d');
                systemChart = new Chart(ctx, {
                    type: 'doughnut',
                    data: {
                        labels: ['CPU', 'Memória', 'Disco'],
                        datasets: [{
                            data: [0, 0, 0],
                            backgroundColor: ['#ff6384', '#36a2eb', '#ffce56'],
                            borderWidth: 0
                        }]
                    },
                    options: {
                        responsive: true,
                        plugins: {
                            legend: { position: 'bottom' }
                        }
                    }
                });
            }
            
            if (metrics) {
                systemChart.data.datasets[0].data = [
                    metrics.cpu_usage || 0,
                    metrics.memory_usage || 0,
                    metrics.disk_usage || 0
                ];
                systemChart.update();
            }
        }
        
        function updateAttackChart(patterns) {
            if (!attackChart) {
                const ctx = document.getElementById('attackChart').getContext('2d');
                attackChart = new Chart(ctx, {
                    type: 'bar',
                    data: {
                        labels: [],
                        datasets: [{
                            label: 'Ataques',
                            data: [],
                            backgroundColor: '#ff6384',
                            borderWidth: 0
                        }]
                    },
                    options: {
                        responsive: true,
                        scales: {
                            y: { beginAtZero: true }
                        },
                        plugins: {
                            legend: { display: false }
                        }
                    }
                });
            }
            
            if (patterns) {
                const labels = Object.keys(patterns);
                const data = Object.values(patterns);
                
                attackChart.data.labels = labels;
                attackChart.data.datasets[0].data = data;
                attackChart.update();
            }
        }
        
        function updateThreatMap(countries) {
            const container = document.getElementById('countryThreats');
            container.innerHTML = '';
            
            for (const [country, count] of Object.entries(countries || {})) {
                const item = document.createElement('div');
                item.className = 'country-threat';
                item.innerHTML = `
                    <span>🏴‍☠️ ${country}</span>
                    <span>${count} ataques</span>
                `;
                container.appendChild(item);
            }
        }
        
        function updateAlerts(alerts) {
            const container = document.getElementById('alertsList');
            container.innerHTML = '';
            
            if (!alerts || alerts.length === 0) {
                container.innerHTML = '<p>Nenhum alerta recente</p>';
                return;
            }
            
            alerts.reverse().forEach(alert => {
                const item = document.createElement('div');
                item.className = 'alert-item';
                item.innerHTML = `
                    <strong>${alert.data.type}</strong>
                    <p>${JSON.stringify(alert.data)}</p>
                    <small>${new Date(alert.timestamp).toLocaleString()}</small>
                `;
                container.appendChild(item);
            });
        }
        
        // Inicializar conexão
        connectWebSocket();
    </script>
</body>
</html>
    """
    
    with open("security_dashboard_realtime.html", "w", encoding="utf-8") as f:
        f.write(dashboard_html)

def main():
    """Demonstra sistema de monitoramento em tempo real"""
    
    print("📊 JGNEXT REAL-TIME SECURITY MONITORING")
    print("=" * 50)
    
    # Inicializar coletor de métricas
    metrics_collector = SecurityMetricsCollector()
    metrics_collector.start_collection()
    
    print(f"\n✅ SISTEMA DE MONITORAMENTO ATIVO:")
    print(f"   📊 Coleta de métricas em tempo real")
    print(f"   💾 Armazenamento em SQLite")
    print(f"   🌍 Geolocalização de ataques")
    print(f"   🚨 Detecção automática de anomalias")
    print(f"   📱 Dashboard WebSocket em tempo real")
    
    # Criar dashboard HTML
    create_security_dashboard_html()
    print(f"   🎨 Dashboard HTML criado: security_dashboard_realtime.html")
    
    # Simular alguns eventos para demonstração
    print(f"\n🧪 SIMULANDO EVENTOS DE SEGURANÇA:")
    
    # Simular ataques de diferentes países
    test_events = [
        ("blocked_request", "192.168.1.100", "medium", {"reason": "rate_limit"}),
        ("failed_login", "10.0.0.50", "high", {"username": "admin", "attempts": 5}),
        ("file_scan", None, "low", {"file": "upload.pdf", "result": "clean"}),
        ("threat_detected", "203.0.113.10", "critical", {"type": "malware", "hash": "abc123"}),
    ]
    
    for event_type, ip, severity, details in test_events:
        event = metrics_collector.record_security_event(event_type, ip, severity, details)
        print(f"   📝 Evento registrado: {event['event_type']} - {severity}")
    
    # Inicializar servidor WebSocket
    print(f"\n🌐 INICIANDO SERVIDOR WEBSOCKET...")
    dashboard_server = SecurityDashboardServer(metrics_collector)
    
    try:
        dashboard_server.start_server()
    except KeyboardInterrupt:
        print(f"\n⏹️ Monitoramento interrompido")
        metrics_collector.stop_collection()

if __name__ == "__main__":
    main()
