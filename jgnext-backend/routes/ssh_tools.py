import paramiko
from flask import Blueprint, request, jsonify

ssh_bp = Blueprint('ssh', __name__, url_prefix='/api/ssh')

@ssh_bp.route('/execute', methods=['POST'])
def execute_ssh_command():
    data = request.json
    host = data.get('host')
    username = data.get('username')
    password = data.get('password')
    command = data.get('command')
    if not all([host, username, password, command]):
        return jsonify({'error': 'Parâmetros obrigatórios: host, username, password, command'}), 400
    try:
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        ssh.connect(host, username=username, password=password, timeout=10)
        stdin, stdout, stderr = ssh.exec_command(command)
        output = stdout.read().decode()
        error = stderr.read().decode()
        ssh.close()
        return jsonify({'output': output, 'error': error})
    except Exception as e:
        return jsonify({'error': str(e)}), 500
