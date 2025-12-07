from flask import Flask
from config import Config
from .extensions import init_db, SessionLocal

# Blueprints твоего проекта
from app.main import main_bp
from app.auth import auth_bp
from app.profile import profile_bp
from app.guides import guides_bp


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    # Инициализация базы
    init_db()

    # Регистрация blueprints
    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(profile_bp)
    app.register_blueprint(guides_bp)

    return app
