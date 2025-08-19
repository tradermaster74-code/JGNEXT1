from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from utils.tenant_onboarding import create_tenant_db
import os

tenant_bp = Blueprint('tenant', __name__)

@tenant_bp.route('/tenants', methods=['POST'])
@jwt_required()
def create_tenant():
    data = request.json
    tenant_name = data.get('tenant_name')
    if not tenant_name:
        return jsonify({'error': 'tenant_name é obrigatório'}), 400
    # Somente admin pode criar tenant
    user_role = data.get('role', 'user')
    if user_role != 'admin':
        return jsonify({'error': 'Apenas administradores podem criar tenants'}), 403
    pg_superuser = os.getenv('PG_SUPERUSER', 'postgres')
    pg_password = os.getenv('PG_SUPERUSER_PASSWORD')
    pg_host = os.getenv('PG_HOST', 'localhost')
    pg_port = int(os.getenv('PG_PORT', 5432))
    db_name, db_user, db_pass = create_tenant_db(tenant_name, pg_superuser, pg_password, pg_host, pg_port)
    return jsonify({
        'db_name': db_name,
        'db_user': db_user,
        'db_pass': db_pass
    }), 201
