"""
🌐 API PARA CONTROLE REMOTO MASTER
===============================

Endpoints REST para controle remoto do PC do administrador master
"""

from flask import Blueprint, request, jsonify, send_file
from services.master_remote_control import master_remote_control
import asyncio
import json
import os
from datetime import datetime
import uuid

# Blueprint para controle master
master_control_bp = Blueprint('master_control', __name__, url_prefix='/api/master-control')

# ENDPOINT - AUTENTICAÇÃO MASTER

@master_control_bp.route('/authenticate', methods=['POST'])
def authenticate_master():
    """Autentica administrador master para controle remoto"""
    
    try:
        data = request.get_json()
        
        auth_data = {
            'master_key': data.get('master_key', ''),
            'biometric': data.get('biometric', ''),
            'location': data.get('location', ''),
            'device_info': data.get('device_info', {})
        }
        
        result = master_remote_control.authenticate_master(auth_data)
        
        if result.get('success'):
            return jsonify({
                'success': True,
                'message': 'Autenticação master bem-sucedida',
                'session_token': result.get('session_token'),
                'permissions': result.get('permissions'),
                'control_active': True
            })
        else:
            return jsonify({
                'success': False,
                'error': result.get('error', 'Falha na autenticação')
            }), 401
            
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@master_control_bp.route('/status', methods=['GET'])
def get_control_status():
    """Retorna status do controle master"""
    
    try:
        return jsonify({
            'success': True,
            'control_active': master_remote_control.control_session_active,
            'authenticated': master_remote_control.is_master_authenticated,
            'session_token': master_remote_control.security_token,
            'permissions': master_remote_control.master_permissions,
            'active_tasks': len(master_remote_control.active_tasks),
            'timestamp': datetime.now().isoformat()
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# ENDPOINTS - CONTROLE DE ARQUIVOS

@master_control_bp.route('/files/operation', methods=['POST'])
def execute_file_operation():
    """Executa operação no sistema de arquivos"""
    
    try:
        data = request.get_json()
        
        operation_data = {
            'operation': data.get('operation'),
            'path': data.get('path', ''),
            'target_path': data.get('target_path', ''),
            'content': data.get('content', '')
        }
        
        result = master_remote_control.execute_file_operation(operation_data)
        
        return jsonify(result)
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@master_control_bp.route('/files/list/<path:directory_path>', methods=['GET'])
def list_directory(directory_path):
    """Lista conteúdo de um diretório"""
    
    try:
        # Decodificar path
        import urllib.parse
        decoded_path = urllib.parse.unquote(directory_path)
        
        operation_data = {
            'operation': 'list_directory',
            'path': decoded_path
        }
        
        result = master_remote_control.execute_file_operation(operation_data)
        
        return jsonify(result)
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@master_control_bp.route('/files/download/<path:file_path>', methods=['GET'])
def download_file(file_path):
    """Download de arquivo do PC"""
    
    try:
        # Decodificar path
        import urllib.parse
        decoded_path = urllib.parse.unquote(file_path)
        
        if not master_remote_control.is_master_authenticated:
            return jsonify({
                'success': False,
                'error': 'Não autenticado'
            }), 401
        
        if os.path.exists(decoded_path) and os.path.isfile(decoded_path):
            return send_file(decoded_path, as_attachment=True)
        else:
            return jsonify({
                'success': False,
                'error': 'Arquivo não encontrado'
            }), 404
            
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# ENDPOINTS - CONTROLE DE PROCESSOS

@master_control_bp.route('/processes/list', methods=['GET'])
def list_processes():
    """Lista processos do sistema"""
    
    try:
        process_data = {
            'action': 'list_processes'
        }
        
        result = master_remote_control.execute_process_control(process_data)
        
        return jsonify(result)
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@master_control_bp.route('/processes/kill/<int:pid>', methods=['POST'])
def kill_process(pid):
    """Termina um processo"""
    
    try:
        process_data = {
            'action': 'kill_process',
            'pid': pid
        }
        
        result = master_remote_control.execute_process_control(process_data)
        
        return jsonify(result)
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@master_control_bp.route('/processes/start', methods=['POST'])
def start_process():
    """Inicia um processo"""
    
    try:
        data = request.get_json()
        
        process_data = {
            'action': 'start_process',
            'command': data.get('command', ''),
            'args': data.get('args', [])
        }
        
        result = master_remote_control.execute_process_control(process_data)
        
        return jsonify(result)
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@master_control_bp.route('/system/info', methods=['GET'])
def get_system_info():
    """Retorna informações do sistema"""
    
    try:
        process_data = {
            'action': 'system_info'
        }
        
        result = master_remote_control.execute_process_control(process_data)
        
        return jsonify(result)
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# ENDPOINTS - CONTROLE DE INTERFACE

@master_control_bp.route('/ui/screenshot', methods=['POST'])
def take_screenshot():
    """Captura screenshot da tela"""
    
    try:
        ui_data = {
            'action': 'screenshot'
        }
        
        result = master_remote_control.execute_ui_control(ui_data)
        
        if result.get('success') and result.get('screenshot_path'):
            # Retornar o arquivo da screenshot
            screenshot_path = result['screenshot_path']
            return send_file(screenshot_path, as_attachment=True, 
                           download_name=f"screenshot_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png")
        else:
            return jsonify(result)
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@master_control_bp.route('/ui/mouse/click', methods=['POST'])
def mouse_click():
    """Executa click do mouse"""
    
    try:
        data = request.get_json()
        
        ui_data = {
            'action': 'mouse_click',
            'x': data.get('x', 0),
            'y': data.get('y', 0),
            'button': data.get('button', 'left'),
            'clicks': data.get('clicks', 1)
        }
        
        result = master_remote_control.execute_ui_control(ui_data)
        
        return jsonify(result)
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@master_control_bp.route('/ui/mouse/move', methods=['POST'])
def mouse_move():
    """Move o mouse"""
    
    try:
        data = request.get_json()
        
        ui_data = {
            'action': 'mouse_move',
            'x': data.get('x', 0),
            'y': data.get('y', 0),
            'duration': data.get('duration', 0.5)
        }
        
        result = master_remote_control.execute_ui_control(ui_data)
        
        return jsonify(result)
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@master_control_bp.route('/ui/keyboard/type', methods=['POST'])
def keyboard_type():
    """Digita texto"""
    
    try:
        data = request.get_json()
        
        ui_data = {
            'action': 'keyboard_type',
            'text': data.get('text', ''),
            'interval': data.get('interval', 0.1)
        }
        
        result = master_remote_control.execute_ui_control(ui_data)
        
        return jsonify(result)
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@master_control_bp.route('/ui/keyboard/hotkey', methods=['POST'])
def keyboard_hotkey():
    """Executa combinação de teclas"""
    
    try:
        data = request.get_json()
        
        ui_data = {
            'action': 'keyboard_hotkey',
            'keys': data.get('keys', [])
        }
        
        result = master_remote_control.execute_ui_control(ui_data)
        
        return jsonify(result)
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# ENDPOINTS - TAREFAS COMPLEXAS

@master_control_bp.route('/tasks/install-software', methods=['POST'])
def install_software():
    """Instala software automaticamente"""
    
    try:
        data = request.get_json()
        
        task_data = {
            'task_type': 'software_installation',
            'software_url': data.get('software_url', ''),
            'install_args': data.get('install_args', '/S')
        }
        
        result = master_remote_control.execute_complex_task(task_data)
        
        return jsonify(result)
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@master_control_bp.route('/tasks/system-cleanup', methods=['POST'])
def system_cleanup():
    """Executa limpeza do sistema"""
    
    try:
        data = request.get_json()
        
        task_data = {
            'task_type': 'system_cleanup',
            'areas': data.get('areas', ['temp', 'cache', 'logs'])
        }
        
        result = master_remote_control.execute_complex_task(task_data)
        
        return jsonify(result)
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@master_control_bp.route('/tasks/backup', methods=['POST'])
def create_backup():
    """Cria backup automatizado"""
    
    try:
        data = request.get_json()
        
        task_data = {
            'task_type': 'backup_creation',
            'source_paths': data.get('source_paths', []),
            'destination': data.get('destination', ''),
            'compression': data.get('compression', True)
        }
        
        result = master_remote_control.execute_complex_task(task_data)
        
        return jsonify(result)
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@master_control_bp.route('/tasks/workflow', methods=['POST'])
def execute_workflow():
    """Executa workflow automatizado"""
    
    try:
        data = request.get_json()
        
        task_data = {
            'task_type': 'automated_workflow',
            'workflow_steps': data.get('workflow_steps', []),
            'parameters': data.get('parameters', {})
        }
        
        result = master_remote_control.execute_complex_task(task_data)
        
        return jsonify(result)
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@master_control_bp.route('/tasks/<task_id>/status', methods=['GET'])
def get_task_status(task_id):
    """Retorna status de uma tarefa"""
    
    try:
        result = master_remote_control.get_task_status(task_id)
        
        return jsonify(result)
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@master_control_bp.route('/tasks/list', methods=['GET'])
def list_tasks():
    """Lista todas as tarefas ativas"""
    
    try:
        return jsonify({
            'success': True,
            'active_tasks': master_remote_control.active_tasks,
            'task_history': list(master_remote_control.task_history.keys())[-10:],  # Últimas 10
            'total_active': len(master_remote_control.active_tasks)
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# ENDPOINTS - COMANDO PERSONALIZADO

@master_control_bp.route('/command/custom', methods=['POST'])
def execute_custom_command():
    """Executa comando personalizado"""
    
    try:
        data = request.get_json()
        
        command_type = data.get('command_type')
        command_data = data.get('command_data', {})
        
        if command_type == 'file_operation':
            result = master_remote_control.execute_file_operation(command_data)
        elif command_type == 'process_control':
            result = master_remote_control.execute_process_control(command_data)
        elif command_type == 'ui_control':
            result = master_remote_control.execute_ui_control(command_data)
        elif command_type == 'complex_task':
            result = master_remote_control.execute_complex_task(command_data)
        else:
            result = {
                'success': False,
                'error': f'Tipo de comando não suportado: {command_type}'
            }
        
        return jsonify(result)
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# ENDPOINT - SHUTDOWN SEGURO

@master_control_bp.route('/shutdown', methods=['POST'])
def shutdown_control():
    """Desativa controle master de forma segura"""
    
    try:
        data = request.get_json()
        confirmation = data.get('confirmation', False)
        
        if confirmation:
            master_remote_control.is_master_authenticated = False
            master_remote_control.control_session_active = False
            master_remote_control.security_token = None
            
            # Log de desconexão
            master_remote_control._log_master_activity('session_ended', {
                'timestamp': datetime.now().isoformat(),
                'reason': 'manual_shutdown'
            })
            
            return jsonify({
                'success': True,
                'message': 'Controle master desativado com segurança'
            })
        else:
            return jsonify({
                'success': False,
                'error': 'Confirmação necessária para shutdown'
            }), 400
            
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

if __name__ == "__main__":
    print("🌐 JGNEXT Master Control API - Endpoints Configurados!")
    print("🎮 Controle Remoto Total do PC")
    print("=" * 50)
    print("📊 Endpoints Disponíveis:")
    print("   🔐 /api/master-control/authenticate - Autenticação master")
    print("   📊 /api/master-control/status - Status do controle")
    print("   📁 /api/master-control/files/* - Operações de arquivo")
    print("   ⚙️ /api/master-control/processes/* - Controle de processos")
    print("   💻 /api/master-control/system/info - Informações do sistema")
    print("   🖱️ /api/master-control/ui/* - Controle de interface")
    print("   🛠️ /api/master-control/tasks/* - Tarefas automatizadas")
    print("   🎯 /api/master-control/command/custom - Comandos personalizados")
    print("   🔒 /api/master-control/shutdown - Shutdown seguro")
