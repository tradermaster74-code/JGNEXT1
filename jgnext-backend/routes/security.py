# -*- coding: utf-8 -*-
"""
ROUTES SECURITY - JGNEXT
========================
Rotas para o sistema de segurança integrado
"""

from flask import Blueprint, request, jsonify, Response
from security_fortress import JGNEXTSecurityFortress
from incident_response import IncidentResponseSystem, SystemHealthMonitor
from disaster_recovery import DisasterRecoverySystem
from realtime_monitoring import SecurityMetricsCollector, SecurityDashboardServer
import json
import threading
import asyncio
from datetime import datetime

# Criar blueprint
security_bp = Blueprint('security', __name__, url_prefix='/api/security')

# Inicializar sistemas de segurança
security_fortress = JGNEXTSecurityFortress()
incident_response = IncidentResponseSystem()
health_monitor = SystemHealthMonitor(incident_response)
disaster_recovery = DisasterRecoverySystem()
metrics_collector = SecurityMetricsCollector()

# Inicializar sistemas
health_monitor.start_monitoring()
metrics_collector.start_collection()

@security_bp.route('/status', methods=['GET'])
def security_status():
    """Retorna status geral da segurança"""
    try:
        status = {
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
                "auto_response_enabled": incident_response.auto_response_enabled,
                "active_threats": len(incident_response.active_threats),
                "incident_history_count": len(incident_response.incident_history)
            },
            "health_monitoring": {
                "status": "active",
                "monitoring": health_monitor.monitoring
            },
            "disaster_recovery": {
                "status": "ready",
                "backup_running": disaster_recovery.backup_running,
                "recovery_log_count": len(disaster_recovery.recovery_log)
            },
            "metrics_collection": {
                "status": "active",
                "collecting": metrics_collector.collecting,
                "blocked_ips_count": len(metrics_collector.metrics["blocked_ips"])
            }
        }
        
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

@security_bp.route('/scan-file', methods=['POST'])
def scan_file():
    """Escaneia arquivo enviado"""
    try:
        if 'file' not in request.files:
            return jsonify({
                "success": False,
                "error": "Nenhum arquivo fornecido"
            }), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({
                "success": False,
                "error": "Nome de arquivo vazio"
            }), 400
        
        # Escanear arquivo
        scan_result = security_fortress.file_scanner.scan_uploaded_file(file)
        
        # Registrar evento
        if not scan_result["is_safe"]:
            metrics_collector.record_security_event(
                "threat_detected",
                request.remote_addr,
                "high",
                {
                    "file": file.filename,
                    "threats": scan_result["threats"],
                    "reason": "malicious_file_upload"
                }
            )
        else:
            metrics_collector.record_security_event(
                "file_scan",
                request.remote_addr,
                "low",
                {
                    "file": file.filename,
                    "result": "clean"
                }
            )
        
        return jsonify({
            "success": True,
            "scan_result": scan_result
        })
        
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@security_bp.route('/sanitize-input', methods=['POST'])
def sanitize_input():
    """Sanitiza entrada de dados"""
    try:
        data = request.get_json()
        if not data or 'input' not in data:
            return jsonify({
                "success": False,
                "error": "Input não fornecido"
            }), 400
        
        input_text = data['input']
        input_type = data.get('type', 'general')
        
        # Sanitizar entrada
        sanitized = security_fortress.input_sanitizer.sanitize_input(input_text, input_type)
        
        # Verificar se houve tentativa de ataque
        is_attack_attempt = sanitized != input_text
        
        if is_attack_attempt:
            metrics_collector.record_security_event(
                "blocked_request",
                request.remote_addr,
                "medium",
                {
                    "input_type": input_type,
                    "attack_detected": True,
                    "original_length": len(input_text),
                    "sanitized_length": len(sanitized)
                }
            )
        
        return jsonify({
            "success": True,
            "sanitized_input": sanitized,
            "attack_detected": is_attack_attempt
        })
        
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@security_bp.route('/network-check', methods=['POST'])
def network_check():
    """Verifica IP contra lista de bloqueios"""
    try:
        data = request.get_json()
        if not data or 'ip' not in data:
            return jsonify({
                "success": False,
                "error": "IP não fornecido"
            }), 400
        
        ip_address = data['ip']
        
        # Verificar IP
        is_blocked = security_fortress.network_security.is_ip_blocked(ip_address)
        rate_limited = security_fortress.network_security.is_rate_limited(ip_address)
        geo_blocked = security_fortress.network_security.is_geo_blocked(ip_address)
        
        result = {
            "ip": ip_address,
            "is_blocked": is_blocked,
            "rate_limited": rate_limited,
            "geo_blocked": geo_blocked,
            "allowed": not (is_blocked or rate_limited or geo_blocked)
        }
        
        if not result["allowed"]:
            metrics_collector.record_security_event(
                "blocked_request",
                ip_address,
                "medium",
                result
            )
        
        return jsonify({
            "success": True,
            "result": result
        })
        
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@security_bp.route('/incidents', methods=['GET'])
def get_incidents():
    """Retorna lista de incidentes de segurança"""
    try:
        incidents = incident_response.incident_history[-50:]  # Últimos 50
        
        return jsonify({
            "success": True,
            "incidents": incidents,
            "total_count": len(incident_response.incident_history)
        })
        
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@security_bp.route('/incidents/<incident_id>', methods=['GET'])
def get_incident_details(incident_id):
    """Retorna detalhes de um incidente específico"""
    try:
        incident = None
        for inc in incident_response.incident_history:
            if inc["id"] == incident_id:
                incident = inc
                break
        
        if not incident:
            return jsonify({
                "success": False,
                "error": "Incidente não encontrado"
            }), 404
        
        return jsonify({
            "success": True,
            "incident": incident
        })
        
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@security_bp.route('/backup', methods=['POST'])
def create_backup():
    """Cria backup manual do sistema"""
    try:
        data = request.get_json() or {}
        backup_name = data.get('name')
        
        # Criar backup
        backup_info = disaster_recovery.create_full_backup(backup_name)
        
        return jsonify({
            "success": True,
            "backup_info": backup_info
        })
        
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@security_bp.route('/backup/list', methods=['GET'])
def list_backups():
    """Lista backups disponíveis"""
    try:
        import os
        backup_dir = disaster_recovery.config["backup_locations"]["local"]
        
        backups = []
        if os.path.exists(backup_dir):
            for file in os.listdir(backup_dir):
                if file.endswith('.tar.gz'):
                    file_path = os.path.join(backup_dir, file)
                    stat = os.stat(file_path)
                    
                    backup_info = {
                        "name": file,
                        "size": stat.st_size,
                        "created": datetime.fromtimestamp(stat.st_ctime).isoformat(),
                        "modified": datetime.fromtimestamp(stat.st_mtime).isoformat()
                    }
                    
                    # Tentar carregar info adicional
                    info_file = f"{file_path}.info"
                    if os.path.exists(info_file):
                        try:
                            with open(info_file, 'r') as f:
                                additional_info = json.load(f)
                                backup_info.update(additional_info)
                        except:
                            pass
                    
                    backups.append(backup_info)
        
        # Ordenar por data de criação (mais recente primeiro)
        backups.sort(key=lambda x: x.get('created', ''), reverse=True)
        
        return jsonify({
            "success": True,
            "backups": backups
        })
        
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@security_bp.route('/restore', methods=['POST'])
def restore_backup():
    """Restaura sistema a partir de backup"""
    try:
        data = request.get_json()
        if not data or 'backup_file' not in data:
            return jsonify({
                "success": False,
                "error": "Arquivo de backup não especificado"
            }), 400
        
        backup_file = data['backup_file']
        components = data.get('components', ["databases", "config", "application", "user_data"])
        
        # Executar restauração em thread separada (operação pesada)
        def restore_thread():
            return disaster_recovery.restore_from_backup(backup_file, components)
        
        import threading
        thread = threading.Thread(target=restore_thread)
        thread.start()
        
        return jsonify({
            "success": True,
            "message": "Restauração iniciada",
            "backup_file": backup_file,
            "components": components
        })
        
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@security_bp.route('/dashboard', methods=['GET'])
def security_dashboard():
    """Retorna dados para dashboard de segurança"""
    try:
        dashboard_data = metrics_collector.get_dashboard_data()
        
        return jsonify({
            "success": True,
            "dashboard": dashboard_data
        })
        
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@security_bp.route('/alerts', methods=['GET'])
def get_alerts():
    """Retorna alertas ativos"""
    try:
        alerts = list(metrics_collector.alerts)
        
        return jsonify({
            "success": True,
            "alerts": alerts
        })
        
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@security_bp.route('/block-ip', methods=['POST'])
def block_ip():
    """Bloqueia IP manualmente"""
    try:
        data = request.get_json()
        if not data or 'ip' not in data:
            return jsonify({
                "success": False,
                "error": "IP não fornecido"
            }), 400
        
        ip_address = data['ip']
        reason = data.get('reason', 'manual_block')
        
        # Bloquear IP
        security_fortress.network_security.block_ip(ip_address, reason)
        
        # Registrar evento
        metrics_collector.record_security_event(
            "ip_blocked",
            ip_address,
            "medium",
            {
                "reason": reason,
                "blocked_by": "manual"
            }
        )
        
        return jsonify({
            "success": True,
            "message": f"IP {ip_address} bloqueado com sucesso"
        })
        
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@security_bp.route('/unblock-ip', methods=['POST'])
def unblock_ip():
    """Desbloqueia IP"""
    try:
        data = request.get_json()
        if not data or 'ip' not in data:
            return jsonify({
                "success": False,
                "error": "IP não fornecido"
            }), 400
        
        ip_address = data['ip']
        
        # Desbloquear IP
        security_fortress.network_security.unblock_ip(ip_address)
        
        # Registrar evento
        metrics_collector.record_security_event(
            "ip_unblocked",
            ip_address,
            "low",
            {
                "unblocked_by": "manual"
            }
        )
        
        return jsonify({
            "success": True,
            "message": f"IP {ip_address} desbloqueado com sucesso"
        })
        
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@security_bp.route('/encrypt', methods=['POST'])
def encrypt_data():
    """Criptografa dados"""
    try:
        data = request.get_json()
        if not data or 'data' not in data:
            return jsonify({
                "success": False,
                "error": "Dados não fornecidos"
            }), 400
        
        raw_data = data['data']
        
        # Criptografar
        encrypted_data = security_fortress.encryption_manager.encrypt_data(raw_data)
        
        return jsonify({
            "success": True,
            "encrypted_data": encrypted_data
        })
        
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@security_bp.route('/decrypt', methods=['POST'])
def decrypt_data():
    """Descriptografa dados"""
    try:
        data = request.get_json()
        if not data or 'encrypted_data' not in data:
            return jsonify({
                "success": False,
                "error": "Dados criptografados não fornecidos"
            }), 400
        
        encrypted_data = data['encrypted_data']
        
        # Descriptografar
        decrypted_data = security_fortress.encryption_manager.decrypt_data(encrypted_data)
        
        return jsonify({
            "success": True,
            "decrypted_data": decrypted_data
        })
        
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500
