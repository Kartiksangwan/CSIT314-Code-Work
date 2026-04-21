from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token
from src import db, bcrypt
from src.models import User, Candidate, Employer

auth_bp = Blueprint('auth', __name__)


@auth_bp.route('/register', methods=['POST'])
def register():
    data = request.get_json()

    required = ['email', 'password', 'role']
    if not all(k in data for k in required):
        return jsonify({'error': 'email, password and role are required'}), 400

    if data['role'] not in ('candidate', 'employer'):
        return jsonify({'error': 'role must be candidate or employer'}), 400

    if User.query.filter_by(email=data['email']).first():
        return jsonify({'error': 'Email already registered'}), 409

    hashed_pw = bcrypt.generate_password_hash(data['password']).decode('utf-8')

    user = User(
        email=data['email'],
        password_hash=hashed_pw,
        role=data['role']
    )
    db.session.add(user)
    db.session.flush()

    if data['role'] == 'candidate':
        if 'full_name' not in data:
            return jsonify({'error': 'full_name is required for candidates'}), 400
        profile = Candidate(
            user_id=user.id,
            full_name=data['full_name'],
            contact_info=data.get('contact_info'),
            education=data.get('education'),
            major=data.get('major'),
            years_experience=data.get('years_experience', 0)
        )
        db.session.add(profile)

    elif data['role'] == 'employer':
        if 'company_name' not in data:
            return jsonify({'error': 'company_name is required for employers'}), 400
        profile = Employer(
            user_id=user.id,
            company_name=data['company_name'],
            company_info=data.get('company_info')
        )
        db.session.add(profile)

    db.session.commit()

    token = create_access_token(identity=user.id)
    return jsonify({
        'message': 'Registration successful',
        'token':   token,
        'user':    user.to_dict()
    }), 201


@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json()

    if not data.get('email') or not data.get('password'):
        return jsonify({'error': 'Email and password required'}), 400

    user = User.query.filter_by(email=data['email']).first()

    if not user or not bcrypt.check_password_hash(user.password_hash, data['password']):
        return jsonify({'error': 'Invalid email or password'}), 401

    token = create_access_token(identity=user.id)
    return jsonify({
        'message': 'Login successful',
        'token':   token,
        'user':    user.to_dict()
    }), 200
