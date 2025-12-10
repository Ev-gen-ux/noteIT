from flask import Flask
from flask_login import current_user

from .config import get_config
from .extensions import bcrypt, csrf, db, login_manager, migrate
from .blueprints.auth import bp as auth_bp
from .blueprints.core import bp as core_bp
from .blueprints.folders import bp as folders_bp
from .blueprints.notes import bp as notes_bp
from .blueprints.search import bp as search_bp
from .services.security import apply_security_headers
from .cli import register_cli


def create_app(config_name: str | None = None) -> Flask:
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_object(get_config(config_name))

    register_extensions(app)
    register_blueprints(app)
    register_cli(app)
    ensure_instance_path(app)

    return app


def register_extensions(app: Flask) -> None:
    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)
    bcrypt.init_app(app)
    csrf.init_app(app)

    @app.after_request
    def add_security_headers(response):
        return apply_security_headers(response)

    @login_manager.user_loader
    def load_user(user_id: str):
        from .models import User

        return User.query.get(int(user_id))

    login_manager.login_view = "auth.login"
    login_manager.login_message_category = "info"

    @app.context_processor
    def inject_sidebar_folders():
        from .models import Folder

        folders = []
        if current_user.is_authenticated:
            folders = (
                Folder.query.filter_by(user_id=current_user.id)
                .order_by(Folder.name.asc())
                .all()
            )
        return {"nav_folders": folders}


def register_blueprints(app: Flask) -> None:
    app.register_blueprint(core_bp)
    app.register_blueprint(auth_bp, url_prefix="/auth")
    app.register_blueprint(notes_bp, url_prefix="/notes")
    app.register_blueprint(folders_bp, url_prefix="/folders")
    app.register_blueprint(search_bp, url_prefix="/search")


def ensure_instance_path(app: Flask) -> None:
    try:
        app.instance_path  # touch property
        app.config.setdefault("SQLALCHEMY_DATABASE_URI", "")
        from pathlib import Path

        Path(app.instance_path).mkdir(parents=True, exist_ok=True)
    except OSError:
        # best-effort creation
        pass

