import os
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from config import Config

db = SQLAlchemy()

# Resolve paths to frontend templates and static assets
BASE_DIR = os.path.abspath(os.path.dirname(__file__))
FRONTEND_DIR = os.path.abspath(os.path.join(BASE_DIR, '..', '..', 'frontend'))
TEMPLATE_DIR = os.path.join(FRONTEND_DIR, 'templates')
STATIC_DIR = os.path.join(FRONTEND_DIR, 'static')

def create_app(config_class=Config):
    app = Flask(__name__, template_folder=TEMPLATE_DIR, static_folder=STATIC_DIR)
    app.config.from_object(config_class)

    db.init_app(app)

    # Register blueprints
    from app.modules.matrix.routes import matrix_bp
    app.register_blueprint(matrix_bp, url_prefix='/matrix')

    from app.modules.systems.routes import systems_bp
    app.register_blueprint(systems_bp, url_prefix='/systems')

    from app.modules.vectors.routes import vectors_bp
    app.register_blueprint(vectors_bp, url_prefix='/vectors')

    from app.modules.transformations.routes import transformations_bp
    app.register_blueprint(transformations_bp, url_prefix='/transformations')

    from app.modules.determinants.routes import determinants_bp
    app.register_blueprint(determinants_bp, url_prefix='/determinants')

    from app.modules.orthogonality.routes import orthogonality_bp
    app.register_blueprint(orthogonality_bp, url_prefix='/orthogonality')

    # Main home route
    @app.route('/')
    def index():
        from flask import render_template
        return render_template('index.html')

    return app
