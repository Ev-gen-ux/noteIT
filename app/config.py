import os
from pathlib import Path


class BaseConfig:
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-change-me")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    INSTANCE_PATH = os.getenv("FLASK_INSTANCE_PATH")

    @staticmethod
    def sqlite_uri(instance_path: str) -> str:
        db_path = Path(instance_path) / "noteit.sqlite"
        return f"sqlite:///{db_path.as_posix()}"


class DevelopmentConfig(BaseConfig):
    DEBUG = True


class ProductionConfig(BaseConfig):
    DEBUG = False
    SESSION_COOKIE_SECURE = True
    REMEMBER_COOKIE_SECURE = True


config_by_name = {
    "development": DevelopmentConfig,
    "production": ProductionConfig,
    "default": DevelopmentConfig,
}


def get_config(name: str | None):
    config_class = config_by_name.get(name or "default", DevelopmentConfig)
    instance_path = os.getenv("FLASK_INSTANCE_PATH", None)

    class Config(config_class):  # type: ignore
        pass

    if instance_path:
        Config.INSTANCE_PATH = instance_path
        Config.SQLALCHEMY_DATABASE_URI = config_class.sqlite_uri(instance_path)
    else:
        default_instance = Path(__file__).resolve().parent.parent / "instance"
        Config.SQLALCHEMY_DATABASE_URI = config_class.sqlite_uri(str(default_instance))

    return Config

