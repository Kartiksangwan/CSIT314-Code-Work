from flask import Blueprint, request, jsonify
from flask_jwt_extended import get_jwt_identity
from src import db
from src.models import JobPosting, Employer, Skill
from src.middleware.auth_middleware import jwt_required_role

job_bp = Blueprint('jobs', __name__)


@job_bp.route('/', methods=['GET'])
@jwt_required_role('candidate', 'employer')
def get_all_jobs():
    jobs = JobPosting.query.filter_by(is_active=True).all()
    return jsonify([j.to_dict() for j in jobs]), 200


@job_bp.route('/<int:job_id>', methods=['GET'])
@jwt_required_role('candidate', 'employer')
def get_job(job_id):
    job = JobPosting.query.get_or_404(job_id)
    return jsonify(job.to_dict()), 200


@job_bp.route('/', methods=['POST'])
@jwt_required_role('employer')
def create_job():
    user_id  = get_jwt_identity()
    employer = Employer.query.filter_by(user_id=user_id).first_or_404()
    data     = request.get_json()

    required = ['title', 'description', 'work_mode']
    if not all(k in data for k in required):
        return jsonify({'error': 'title, description and work_mode are required'}), 400

    job = JobPosting(
        employer_id          = employer.id,
        title                = data['title'],
        description          = data['description'],
        education_required   = data.get('education_required'),
        work_mode            = data['work_mode'],
        location             = data.get('location'),
        years_experience_req = data.get('years_experience_req', 0)
    )

    if 'skills' in data:
        for skill_name in data['skills']:
            skill = Skill.query.filter_by(name=skill_name.lower()).first()
            if not skill:
                skill = Skill(name=skill_name.lower())
                db.session.add(skill)
            job.skills.append(skill)

    db.session.add(job)
    db.session.commit()
    return jsonify(job.to_dict()), 201


@job_bp.route('/<int:job_id>', methods=['PUT'])
@jwt_required_role('employer')
def update_job(job_id):
    user_id  = get_jwt_identity()
    employer = Employer.query.filter_by(user_id=user_id).first_or_404()
    job      = JobPosting.query.filter_by(id=job_id, employer_id=employer.id).first_or_404()
    data     = request.get_json()

    job.title                = data.get('title',                job.title)
    job.description          = data.get('description',          job.description)
    job.education_required   = data.get('education_required',   job.education_required)
    job.work_mode            = data.get('work_mode',            job.work_mode)
    job.location             = data.get('location',             job.location)
    job.years_experience_req = data.get('years_experience_req', job.years_experience_req)

    if 'skills' in data:
        skill_objects = []
        for skill_name in data['skills']:
            skill = Skill.query.filter_by(name=skill_name.lower()).first()
            if not skill:
                skill = Skill(name=skill_name.lower())
                db.session.add(skill)
            skill_objects.append(skill)
        job.skills = skill_objects

    db.session.commit()
    return jsonify(job.to_dict()), 200


@job_bp.route('/<int:job_id>', methods=['DELETE'])
@jwt_required_role('employer')
def delete_job(job_id):
    user_id  = get_jwt_identity()
    employer = Employer.query.filter_by(user_id=user_id).first_or_404()
    job      = JobPosting.query.filter_by(id=job_id, employer_id=employer.id).first_or_404()

    job.is_active = False
    db.session.commit()
    return jsonify({'message': 'Job posting deactivated'}), 200
