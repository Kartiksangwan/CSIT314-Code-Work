from flask import Blueprint, jsonify
from flask_jwt_extended import get_jwt_identity
from src.models import Candidate, Employer, JobPosting
from src.services.recommendation_service import generate_top_k_for_candidate, generate_top_n_for_job
from src.middleware.auth_middleware import jwt_required_role

recommendation_bp = Blueprint('recommendations', __name__)


@recommendation_bp.route('/jobs', methods=['GET'])
@jwt_required_role('candidate')
def top_k_jobs():
    """
    GET /api/recommendations/jobs
    Returns Top-K recommended jobs for the logged-in candidate.
    """
    user_id   = get_jwt_identity()
    candidate = Candidate.query.filter_by(user_id=user_id).first_or_404()
    results   = generate_top_k_for_candidate(candidate.id, k=10)
    return jsonify(results), 200


@recommendation_bp.route('/candidates/<int:job_id>', methods=['GET'])
@jwt_required_role('employer')
def top_n_candidates(job_id):
    """
    GET /api/recommendations/candidates/<job_id>
    Returns Top-N recommended candidates for a given job posting.
    Only the employer who owns the job can call this.
    """
    user_id  = get_jwt_identity()
    employer = Employer.query.filter_by(user_id=user_id).first_or_404()
    job      = JobPosting.query.filter_by(id=job_id, employer_id=employer.id).first_or_404()
    results  = generate_top_n_for_job(job.id, n=10)
    return jsonify(results), 200
