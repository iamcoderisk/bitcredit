from flask import Flask, session
from flask_sqlalchemy import SQLAlchemy
from flask_wtf.csrf import CSRFProtect
import os
from dotenv import load_dotenv

load_dotenv()
db = SQLAlchemy()
csrf = CSRFProtect()

def create_app(config_name=None):
    app = Flask(__name__)
    
    # Basic configuration
    app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')
    app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL')
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    
    # Session config
    app.config['SESSION_COOKIE_HTTPONLY'] = True
    app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'
    app.config['PERMANENT_SESSION_LIFETIME'] = 86400
    
    # CSRF config
    app.config['WTF_CSRF_ENABLED'] = True
    app.config['WTF_CSRF_TIME_LIMIT'] = None
    
    # Initialize extensions
    db.init_app(app)
    csrf.init_app(app)
    
    # Context processor to inject current_user into all templates
    @app.context_processor
    def inject_user():
        from app.models.models import User
        user_id = session.get('user_id')
        current_user = None
        unread_notifications = 0
        
        if user_id:
            current_user = User.query.get(user_id)
            # Try to get notification count
            try:
                from app.models.models import Notification
                unread_notifications = Notification.query.filter_by(
                    user_id=user_id, is_read=False
                ).count()
            except:
                pass
        
        return {
            'current_user': current_user,
            'unread_notifications': unread_notifications
        }
    
    # Register blueprints
    from app.controllers.main_controller import main_bp
    from app.controllers.auth_controller import auth_bp
    from app.controllers.dashboard_controller import dashboard_bp
    
    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(dashboard_bp, url_prefix='/dashboard')
    
    return app
