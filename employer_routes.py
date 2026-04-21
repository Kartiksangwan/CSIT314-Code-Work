from flask import Blueprint, request, jsonify
from flask_jwt_extended import get_jwt_identity
from src import db
from src.models import Employer
from src.middleware.auth_middleware import jwt_required_role

employer_bp = Blueprint('employers', __name__)


@employer_bp.route('/me', methods=['GET'])
@jwt_required_role('employer')
def get_my_profile():
    user_id  = get_jwt_identity()
    employer = Employer.query.filter_by(user_id=user_id).first_or_404()
    return jsonify(employer.to_dict()), 200


@employer_bp.route('/me', methods=['PUT'])
@jwt_required_role('employer')
def update_my_profile():
    user_id  = get_jwt_identity()
    employer = Employer.query.filter_by(user_id=user_id).first_or_404()
    data     = request.get_json()

    employer.company_name = data.get('company_name', employer.company_name)
    employer.company_info = data.get('company_info', employer.company_info)

    db.session.commit()
    return jsonify(employer.to_dict()), 200
