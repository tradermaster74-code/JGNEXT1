from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from models.credit import Credit

credits_bp = Blueprint('credits', __name__, url_prefix='/api')

@credits_bp.route('/credits', methods=['GET'])
@jwt_required()
def consultar_creditos():
    user_id = get_jwt_identity()
    credit = Credit.query.filter_by(user_id=user_id).first()
    return jsonify({"credits": credit.credits if credit else 0})