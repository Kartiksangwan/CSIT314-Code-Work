from flask import Blueprint, request, jsonify
from flask_jwt_extended import get_jwt_identity
from src import db
from src.models import Candidate, Skill, User
from src.middleware.auth_middleware import jwt_required_role

candidate_bp = Blueprint('candidates', __name__)


@candidate_bp.route('/', methods=['GET'])
@jwt_required_role('candidate', 'employer')
def get_all_candidates():
    candidates = Candidate.query.all()
    return jsonify([c.to_dict() for c in candidates]), 200


@candidate_bp.route('/<int:candidate_id>', methods=['GET'])
@jwt_required_role('candidate', 'employer')
def get_candidate(candidate_id):
    candidate = Candidate.query.get_or_404(candidate_id)
    return jsonify(candidate.to_dict()), 200


@candidate_bp.route('/me', methods=['GET'])
@jwt_required_role('candidate')
def get_my_profile():
    user_id   = get_jwt_identity()
    candidate = Candidate.query.filter_by(user_id=user_id).first_or_404()
    return jsonify(candidate.to_dict()), 200


@candidate_bp.route('/me', methods=['PUT'])
@jwt_required_role('candidate')
def update_my_profile():
    user_id   = get_jwt_identity()
    candidate = Candidate.query.filter_by(user_id=user_id).first_or_404()
    data      = request.get_json()

    candidate.full_name        = data.get('full_name',        candidate.full_name)
    candidate.contact_info     = data.get('contact_info',     candidate.contact_info)
    candidate.education        = data.get('education',        candidate.education)
    candidate.major            = data.get('major',            candidate.major)
    candidate.years_experience = data.get('years_experience', candidate.years_experience)

    # Update skills if provided
    if 'skills' in data:
        skill_objects = []
        for skill_name in data['skills']:
            skill = Skill.query.filter_by(name=skill_name.lower()).first()
            if not skill:
                skill = Skill(name=skill_name.lower())
                db.session.add(skill)
            skill_objects.append(skill)
        candidate.skills = skill_objects

    db.session.commit()
    return jsonify(candidate.to_dict()), 200
