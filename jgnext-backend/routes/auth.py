from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token
from models.user import User
from extensions import db
from utils.security import check_password

auth_bp = Blueprint('auth', __name__, url_prefix='/api')


# Login com log de acesso
from models.agent import AccessLog
@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.json
    user = User.query.filter_by(email=data.get('email')).first()
    if user and check_password(data.get('password'), user.password):
        access_token = create_access_token(identity=str(user.id))
        # Log de acesso
        log = AccessLog(user_id=user.id, action='login', details='Login realizado com sucesso')
        from extensions import db
        db.session.add(log)
        db.session.commit()
        return jsonify(access_token=access_token, user={"id": user.id, "name": user.name, "role": user.role})
    return jsonify({"msg": "Credenciais inválidas"}), 401