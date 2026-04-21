import os
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager
from flask_bcrypt import Bcrypt
from flask_cors import CORS
from dotenv import load_dotenv

load_dotenv()

db = SQLAlchemy()
jwt = JWTManager()
bcrypt = Bcrypt()

def create_app():
    app = Flask(__name__)

    # ── Database config ──────────────────────────────────────────
    app.config['SQLALCHEMY_DATABASE_URI'] = (
        f"mysql+pymysql://{os.getenv('DB_USER')}:{os.getenv('DB_PASSWORD')}"
        f"@{os.getenv('DB_HOST')}:{os.getenv('DB_PORT')}/{os.getenv('DB_NAME')}"
    )
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    # ── JWT config ───────────────────────────────────────────────
    app.config['JWT_SECRET_KEY'] = os.getenv('JWT_SECRET_KEY')

    # ── Init extensions ──────────────────────────────────────────
    db.init_app(app)
    jwt.init_app(app)
    bcrypt.init_app(app)
    CORS(app)

    # ── Register blueprints (routes) ─────────────────────────────
    from src.routes.auth_routes import auth_bp
    from src.routes.candidate_routes import candidate_bp
    from src.routes.employer_routes import employer_bp
    from src.routes.job_routes import job_bp
    from src.routes.search_routes import search_bp
    from src.routes.recommendation_routes import recommendation_bp

    app.register_blueprint(auth_bp,           url_prefix='/api/auth')
    app.register_blueprint(candidate_bp,      url_prefix='/api/candidates')
    app.register_blueprint(employer_bp,       url_prefix='/api/employers')
    app.register_blueprint(job_bp,            url_prefix='/api/jobs')
    app.register_blueprint(search_bp,         url_prefix='/api/search')
    app.register_blueprint(recommendation_bp, url_prefix='/api/recommendations')

    return app
