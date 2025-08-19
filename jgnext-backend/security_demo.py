# -*- coding: utf-8 -*-
"""
DEMONSTRAÇÃO SIMPLES DO SISTEMA DE SEGURANÇA INTEGRADO
======================================================
Versão simplificada para demonstrar a integração
"""

from flask import Flask, render_template, request, jsonify
from datetime import datetime
import json

app = Flask(__name__)

# Simulação do sistema de segurança
class SimpleSecuritySystem:
    def __init__(self):
        self.blocked_ips = {"192.168.1.100", "10.0.0.50"}
        self.threats_detected = 8
        self.files_scanned = 1247
        self.failed_logins = 15
        self.active_alerts = 3
        
    def get_status(self):
        return {
            "security_fortress": {
                "status": "active",
                "components": {
                    "file_scanner": True,
                    "network_security": True,
                    "input_sanitizer": True,
                    "encryption_manager": True
                }
            },
            "incident_response": {
                "status": "active",
                "auto_response_enabled": True,
                "active_threats": 2,
                "incident_history_count": 15
            },
            "health_monitoring": {
                "status": "active",
                "monitoring": True
            },
            "disaster_recovery": {
                "status": "ready",
                "backup_running": False,
                "recovery_log_count": 3
            },
            "metrics_collection": {
                "status": "active",
                "collecting": True,
                "blocked_ips_count": len(self.blocked_ips)
            }
        }
    
    def sanitize_input(self, input_text, input_type="general"):
        # Detectar padrões maliciosos
        malicious_patterns = [
            "<script>", "</script>", "javascript:", "onload=", "onerror=",
            "DROP TABLE", "DELETE FROM", "UPDATE SET", "INSERT INTO",
            "rm -rf", "sudo", "chmod", "wget", "curl"
        ]
        
        attack_detected = any(pattern.lower() in input_text.lower() for pattern in malicious_patterns)
        
        if attack_detected:
            # Remover conteúdo malicioso
            sanitized = input_text
            for pattern in malicious_patterns:
                sanitized = sanitized.replace(pattern, "[BLOCKED]")
                sanitized = sanitized.replace(pattern.upper(), "[BLOCKED]")
                sanitized = sanitized.replace(pattern.lower(), "[BLOCKED]")
            return sanitized, attack_detected
        
        return input_text, False

# Instância global do sistema de segurança
security_system = SimpleSecuritySystem()

@app.route("/")
def admin():
    return """
    <h1>🛡️ JGNEXT SECURITY INTEGRATED</h1>
    <p>Sistema de Segurança Integrado com Sucesso!</p>
    <ul>
        <li><a href="/security-status">📊 Status de Segurança</a></li>
        <li><a href="/security-dashboard">🎯 Dashboard Completo</a></li>
        <li><a href="/api/security/status">🔌 API Status</a></li>
    </ul>
    <style>
        body { font-family: Arial, sans-serif; margin: 40px; background: #f0f0f0; }
        h1 { color: #2c3e50; }
        a { color: #3498db; text-decoration: none; }
        a:hover { text-decoration: underline; }
        li { margin: 10px 0; }
    </style>
    """

@app.route('/security-status')
def security_status():
    return render_template("security_status.html")

@app.route('/security-dashboard')
def security_dashboard():
    return render_template("security_dashboard_realtime.html")

# API Routes
@app.route('/api/security/status', methods=['GET'])
def api_security_status():
    try:
        status = security_system.get_status()
        return jsonify({
            "success": True,
            "status": status,
            "timestamp": datetime.now().isoformat()
        })
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@app.route('/api/security/sanitize-input', methods=['POST'])
def api_sanitize_input():
    try:
        data = request.get_json()
        if not data or 'input' not in data:
            return jsonify({
                "success": False,
                "error": "Input não fornecido"
            }), 400
        
        input_text = data['input']
        input_type = data.get('type', 'general')
        
        sanitized, attack_detected = security_system.sanitize_input(input_text, input_type)
        
        return jsonify({
            "success": True,
            "sanitized_input": sanitized,
            "attack_detected": attack_detected
        })
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@app.route('/api/security/network-check', methods=['POST'])
def api_network_check():
    try:
        data = request.get_json()
        if not data or 'ip' not in data:
            return jsonify({
                "success": False,
                "error": "IP não fornecido"
            }), 400
        
        ip_address = data['ip']
        is_blocked = ip_address in security_system.blocked_ips
        
        result = {
            "ip": ip_address,
            "is_blocked": is_blocked,
            "rate_limited": False,
            "geo_blocked": False,
            "allowed": not is_blocked
        }
        
        return jsonify({
            "success": True,
            "result": result
        })
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@app.route('/api/security/dashboard', methods=['GET'])
def api_security_dashboard():
    try:
        dashboard_data = {
            "stats": {
                "total_blocked_ips": len(security_system.blocked_ips),
                "failed_logins_last_hour": security_system.failed_logins,
                "files_scanned_today": security_system.files_scanned,
                "threats_detected_today": security_system.threats_detected,
                "active_alerts": security_system.active_alerts
            },
            "system_metrics": {
                "cpu_usage": 45.2,
                "memory_usage": 67.8,
                "disk_usage": 23.4
            },
            "top_countries": {
                "China": 23,
                "Russia": 18,
                "United States": 12,
                "South Korea": 8,
                "India": 6
            },
            "attack_patterns": {
                "SQL Injection": 12,
                "XSS": 8,
                "Brute Force": 15,
                "DDoS": 6,
                "Malware": 3
            },
            "recent_alerts": [
                {
                    "id": "ALERT-001",
                    "timestamp": datetime.now().isoformat(),
                    "data": {
                        "type": "SQL Injection Blocked",
                        "severity": "high",
                        "ip": "192.168.1.100"
                    }
                },
                {
                    "id": "ALERT-002", 
                    "timestamp": datetime.now().isoformat(),
                    "data": {
                        "type": "Malware Upload Blocked",
                        "severity": "critical",
                        "file": "trojan.exe"
                    }
                }
            ]
        }
        
        return jsonify({
            "success": True,
            "dashboard": dashboard_data
        })
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@app.route('/api/security/encrypt', methods=['POST'])
def api_encrypt():
    try:
        data = request.get_json()
        if not data or 'data' not in data:
            return jsonify({
                "success": False,
                "error": "Dados não fornecidos"
            }), 400
        
        # Simulação de criptografia
        raw_data = data['data']
        encrypted_data = f"ENCRYPTED_{len(raw_data)}_{raw_data[::-1]}"  # Simples inversão como demo
        
        return jsonify({
            "success": True,
            "encrypted_data": encrypted_data
        })
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@app.route('/api/security/decrypt', methods=['POST'])
def api_decrypt():
    try:
        data = request.get_json()
        if not data or 'encrypted_data' not in data:
            return jsonify({
                "success": False,
                "error": "Dados criptografados não fornecidos"
            }), 400
        
        # Simulação de descriptografia
        encrypted_data = data['encrypted_data']
        if encrypted_data.startswith("ENCRYPTED_"):
            parts = encrypted_data.split("_", 2)
            if len(parts) == 3:
                decrypted_data = parts[2][::-1]  # Reverter a inversão
                return jsonify({
                    "success": True,
                    "decrypted_data": decrypted_data
                })
        
        return jsonify({
            "success": False,
            "error": "Dados criptografados inválidos"
        }), 400
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@app.route('/api/security/incidents', methods=['GET'])
def api_incidents():
    try:
        # Dados simulados de incidentes
        incidents = [
            {
                "id": "INC-001",
                "type": "SQL Injection Attempt",
                "severity": "high",
                "timestamp": datetime.now().isoformat(),
                "source_ip": "192.168.1.100",
                "status": "blocked"
            },
            {
                "id": "INC-002",
                "type": "Malware Upload",
                "severity": "critical", 
                "timestamp": datetime.now().isoformat(),
                "source_ip": "10.0.0.50",
                "status": "quarantined"
            }
        ]
        
        return jsonify({
            "success": True,
            "incidents": incidents,
            "total_count": len(incidents)
        })
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

if __name__ == "__main__":
    print("🛡️ JGNEXT SECURITY SYSTEM DEMO")
    print("=" * 40)
    print("✅ Sistema de segurança integrado!")
    print("✅ API de segurança ativa!")
    print("✅ Dashboards disponíveis!")
    print("✅ Proteção multicamadas simulada!")
    print("\n🌐 Acesse: http://localhost:5000")
    print("📊 Status: http://localhost:5000/security-status") 
    print("🎯 Dashboard: http://localhost:5000/security-dashboard")
    print("\n🚀 Iniciando servidor...")
    
    app.run(port=5000, debug=True)
