from flask import Flask
from flask_migrate import Migrate
from config import config
import os


migrate = Migrate()


def create_app(config_name=None):
    """Application factory function"""
    if config_name is None:
        config_name = os.environ.get('FLASK_ENV', 'development')
    
    # Ensure templates and static folders use the project-level directories
    project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
    template_dir = os.path.join(project_root, 'templates')
    static_dir = os.path.join(project_root, 'static')

    app = Flask(__name__, template_folder=template_dir, static_folder=static_dir)
    app.config.from_object(config.get(config_name, config['default']))
    
    # Initialize extensions
    from models import db
    db.init_app(app)
    migrate.init_app(app, db)
    
    # Register blueprints
    from app.main import main_bp
    from app.auth import auth_bp
    from app.notes import notes_bp
    
    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(notes_bp)
    
    # Create upload folder if it doesn't exist
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    
    # Create database tables
    with app.app_context():
        db.create_all()
    
    return app
