from functools import wraps
from flask_jwt_extended import verify_jwt_in_request, get_jwt_identity
from flask import jsonify
from src.models import User

def jwt_required_role(*roles):
    """
    Decorator that checks:
    1. A valid JWT token exists in the request header
    2. The logged-in user's role matches one of the allowed roles
    """
    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            verify_jwt_in_request()
            user_id = get_jwt_identity()
            user = User.query.get(user_id)

            if not user:
                return jsonify({'error': 'User not found'}), 404

            if user.role not in roles:
                return jsonify({'error': 'Access forbidden: insufficient role'}), 403

            return fn(*args, **kwargs)
        return wrapper
    return decorator
