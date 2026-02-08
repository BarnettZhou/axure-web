from flask import Flask
from .config import Config
from .extensions import db
from .routes.management import management_bp
from .routes.project import project_bp

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    # 初始化扩展
    db.init_app(app)

    # 注册蓝图
    app.register_blueprint(management_bp)
    app.register_blueprint(project_bp)

    # 初始化数据库
    with app.app_context():
        db.create_all()

    return app