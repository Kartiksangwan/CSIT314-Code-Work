from flask import Blueprint, request, jsonify
from src.models import JobPosting, Candidate, Skill
from src.middleware.auth_middleware import jwt_required_role

search_bp = Blueprint('search', __name__)


@search_bp.route('/jobs', methods=['GET'])
@jwt_required_role('candidate', 'employer')
def search_jobs():
    """
    Keyword search on job title + description.
    GET /api/search/jobs?q=python
    """
    keyword = request.args.get('q', '').strip()
    if not keyword:
        return jsonify({'error': 'Query parameter q is required'}), 400

    results = JobPosting.query.filter(
        JobPosting.is_active == True,
        JobPosting.description.ilike(f'%{keyword}%') |
        JobPosting.title.ilike(f'%{keyword}%')
    ).all()

    return jsonify([j.to_dict() for j in results]), 200


@search_bp.route('/candidates', methods=['GET'])
@jwt_required_role('employer')
def filter_candidates():
    """
    Filter candidates by skill, education, or experience.
    GET /api/search/candidates?skill=python&education=bachelor&min_exp=2
    """
    skill_name = request.args.get('skill', '').strip().lower()
    education  = request.args.get('education', '').strip()
    min_exp    = request.args.get('min_exp', type=int)

    query = Candidate.query

    if skill_name:
        skill = Skill.query.filter_by(name=skill_name).first()
        if skill:
            query = query.filter(Candidate.skills.contains(skill))
        else:
            return jsonify([]), 200

    if education:
        query = query.filter(Candidate.education.ilike(f'%{education}%'))

    if min_exp is not None:
        query = query.filter(Candidate.years_experience >= min_exp)

    results = query.all()
    return jsonify([c.to_dict() for c in results]), 200
