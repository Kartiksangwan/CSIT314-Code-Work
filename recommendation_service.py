from src.models import Candidate, JobPosting, Recommendation
from src import db


def compute_score(candidate: Candidate, job: JobPosting) -> float:
    """
    Computes a match score between a candidate and a job.
    Score is based on 3 factors:

    1. Skill overlap      — what % of the job's required skills does the candidate have
    2. Experience match   — does the candidate meet the experience requirement
    3. Education match    — does the candidate's education match what the job wants

    Returns a float between 0.0 and 1.0
    """
    score = 0.0

    # ── 1. Skill overlap (worth 60% of total score) ──────────────
    candidate_skills = {s.name for s in candidate.skills}
    job_skills       = {s.name for s in job.skills}

    if job_skills:
        overlap       = candidate_skills & job_skills
        skill_score   = len(overlap) / len(job_skills)
        score        += skill_score * 0.6

    # ── 2. Experience match (worth 30% of total score) ───────────
    if candidate.years_experience >= job.years_experience_req:
        score += 0.3

    # ── 3. Education keyword match (worth 10% of total score) ────
    if (candidate.education and job.education_required and
            job.education_required.lower() in candidate.education.lower()):
        score += 0.1

    return round(score, 4)


def generate_top_k_for_candidate(candidate_id: int, k: int = 10):
    """
    Top-K: For a given CANDIDATE, find the K most relevant job postings.
    Called when a candidate logs in or refreshes their homepage.
    """
    candidate = Candidate.query.get(candidate_id)
    if not candidate:
        return []

    jobs = JobPosting.query.filter_by(is_active=True).all()

    scored = []
    for job in jobs:
        s = compute_score(candidate, job)
        scored.append((job, s))

    # Sort descending by score, take top K
    scored.sort(key=lambda x: x[1], reverse=True)
    top_k = scored[:k]

    # Save/update scores in recommendation table
    for job, score in top_k:
        existing = Recommendation.query.filter_by(
            candidate_id=candidate_id,
            job_id=job.id
        ).first()

        if existing:
            existing.score = score
        else:
            rec = Recommendation(
                candidate_id=candidate_id,
                job_id=job.id,
                score=score
            )
            db.session.add(rec)

    db.session.commit()

    return [
        {**job.to_dict(), 'match_score': score}
        for job, score in top_k
    ]


def generate_top_n_for_job(job_id: int, n: int = 10):
    """
    Top-N: For a given JOB POSTING, find the N most suitable candidates.
    Called when an employer views their job posting.
    """
    job = JobPosting.query.get(job_id)
    if not job:
        return []

    candidates = Candidate.query.all()

    scored = []
    for candidate in candidates:
        s = compute_score(candidate, job)
        scored.append((candidate, s))

    scored.sort(key=lambda x: x[1], reverse=True)
    top_n = scored[:n]

    for candidate, score in top_n:
        existing = Recommendation.query.filter_by(
            candidate_id=candidate.id,
            job_id=job_id
        ).first()

        if existing:
            existing.score = score
        else:
            rec = Recommendation(
                candidate_id=candidate.id,
                job_id=job_id,
                score=score
            )
            db.session.add(rec)

    db.session.commit()

    return [
        {**candidate.to_dict(), 'match_score': score}
        for candidate, score in top_n
    ]
