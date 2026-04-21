from src import db
from datetime import datetime

# ── Junction table: candidate <-> skill ──────────────────────────
candidate_skill = db.Table('candidate_skill',
    db.Column('candidate_id', db.Integer, db.ForeignKey('candidate.id'), primary_key=True),
    db.Column('skill_id',     db.Integer, db.ForeignKey('skill.id'),     primary_key=True)
)

# ── Junction table: job <-> skill ────────────────────────────────
job_skill = db.Table('job_skill',
    db.Column('job_id',   db.Integer, db.ForeignKey('job_posting.id'), primary_key=True),
    db.Column('skill_id', db.Integer, db.ForeignKey('skill.id'),       primary_key=True)
)


class User(db.Model):
    __tablename__ = 'user'

    id            = db.Column(db.Integer,     primary_key=True)
    email         = db.Column(db.String(255), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role          = db.Column(db.Enum('candidate', 'employer'), nullable=False)
    created_at    = db.Column(db.DateTime, default=datetime.utcnow)

    candidate = db.relationship('Candidate', backref='user', uselist=False)
    employer  = db.relationship('Employer',  backref='user', uselist=False)

    def to_dict(self):
        return {
            'id':         self.id,
            'email':      self.email,
            'role':       self.role,
            'created_at': self.created_at.isoformat()
        }


class Candidate(db.Model):
    __tablename__ = 'candidate'

    id               = db.Column(db.Integer,     primary_key=True)
    user_id          = db.Column(db.Integer,     db.ForeignKey('user.id'), unique=True, nullable=False)
    full_name        = db.Column(db.String(255), nullable=False)
    contact_info     = db.Column(db.String(255))
    education        = db.Column(db.String(255))
    major            = db.Column(db.String(255))
    years_experience = db.Column(db.Integer,     default=0)
    resume_path      = db.Column(db.String(500))
    updated_at       = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    skills      = db.relationship('Skill',          secondary=candidate_skill, backref='candidates')
    applications= db.relationship('Application',    backref='candidate')
    recommendations = db.relationship('Recommendation', backref='candidate')

    def to_dict(self):
        return {
            'id':               self.id,
            'user_id':          self.user_id,
            'full_name':        self.full_name,
            'contact_info':     self.contact_info,
            'education':        self.education,
            'major':            self.major,
            'years_experience': self.years_experience,
            'resume_path':      self.resume_path,
            'skills':           [s.name for s in self.skills]
        }


class Employer(db.Model):
    __tablename__ = 'employer'

    id           = db.Column(db.Integer,     primary_key=True)
    user_id      = db.Column(db.Integer,     db.ForeignKey('user.id'), unique=True, nullable=False)
    company_name = db.Column(db.String(255), nullable=False)
    company_info = db.Column(db.Text)
    updated_at   = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    job_postings = db.relationship('JobPosting', backref='employer')

    def to_dict(self):
        return {
            'id':           self.id,
            'user_id':      self.user_id,
            'company_name': self.company_name,
            'company_info': self.company_info
        }


class Skill(db.Model):
    __tablename__ = 'skill'

    id   = db.Column(db.Integer,     primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)

    def to_dict(self):
        return {'id': self.id, 'name': self.name}


class JobPosting(db.Model):
    __tablename__ = 'job_posting'

    id                   = db.Column(db.Integer,     primary_key=True)
    employer_id          = db.Column(db.Integer,     db.ForeignKey('employer.id'), nullable=False)
    title                = db.Column(db.String(255), nullable=False)
    description          = db.Column(db.Text,        nullable=False)
    education_required   = db.Column(db.String(255))
    work_mode            = db.Column(db.Enum('remote', 'on-site', 'hybrid'), nullable=False)
    location             = db.Column(db.String(255))
    years_experience_req = db.Column(db.Integer, default=0)
    is_active            = db.Column(db.Boolean, default=True)
    posted_at            = db.Column(db.DateTime, default=datetime.utcnow)

    skills          = db.relationship('Skill',          secondary=job_skill, backref='job_postings')
    applications    = db.relationship('Application',    backref='job_posting')
    recommendations = db.relationship('Recommendation', backref='job_posting')

    def to_dict(self):
        return {
            'id':                   self.id,
            'employer_id':          self.employer_id,
            'title':                self.title,
            'description':          self.description,
            'education_required':   self.education_required,
            'work_mode':            self.work_mode,
            'location':             self.location,
            'years_experience_req': self.years_experience_req,
            'is_active':            self.is_active,
            'posted_at':            self.posted_at.isoformat(),
            'skills':               [s.name for s in self.skills]
        }


class Application(db.Model):
    __tablename__ = 'application'

    id           = db.Column(db.Integer, primary_key=True)
    candidate_id = db.Column(db.Integer, db.ForeignKey('candidate.id'),   nullable=False)
    job_id       = db.Column(db.Integer, db.ForeignKey('job_posting.id'), nullable=False)
    status       = db.Column(db.Enum('pending', 'reviewed', 'accepted', 'rejected'), default='pending')
    applied_at   = db.Column(db.DateTime, default=datetime.utcnow)

    __table_args__ = (db.UniqueConstraint('candidate_id', 'job_id'),)

    def to_dict(self):
        return {
            'id':           self.id,
            'candidate_id': self.candidate_id,
            'job_id':       self.job_id,
            'status':       self.status,
            'applied_at':   self.applied_at.isoformat()
        }


class Recommendation(db.Model):
    __tablename__ = 'recommendation'

    id           = db.Column(db.Integer, primary_key=True)
    candidate_id = db.Column(db.Integer, db.ForeignKey('candidate.id'),   nullable=False)
    job_id       = db.Column(db.Integer, db.ForeignKey('job_posting.id'), nullable=False)
    score        = db.Column(db.Float,   nullable=False)
    generated_at = db.Column(db.DateTime, default=datetime.utcnow)

    __table_args__ = (db.UniqueConstraint('candidate_id', 'job_id'),)

    def to_dict(self):
        return {
            'id':           self.id,
            'candidate_id': self.candidate_id,
            'job_id':       self.job_id,
            'score':        self.score,
            'generated_at': self.generated_at.isoformat()
        }
