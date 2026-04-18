# Web模块
from flask import Flask

__all__ = ['create_app']


def create_app(config=None):
    """创建并配置Flask应用

    Args:
        config: 配置字典，可选

    Returns:
        Flask应用实例
    """
    app = Flask(__name__,
                template_folder='templates',
                static_folder='static')

    # 默认配置
    app.config['SECRET_KEY'] = 'transfusion-csp-secret-key-2024'
    app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB
    app.config['UPLOAD_FOLDER'] = 'data/uploads'
    app.config['LEDGER_FILE'] = 'data/ledger.json'

    # 应用自定义配置
    if config:
        app.config.update(config)

    return app