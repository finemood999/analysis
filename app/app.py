"""Flask应用初始化文件"""

from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from app.config import config

# 初始化数据库
db = SQLAlchemy()

def create_app(config_name="development"):
    """创建Flask应用实例"""
    import os
    # 获取项目根目录
    basedir = os.path.abspath(os.path.dirname(os.path.dirname(__file__)))
    # 指定模板和静态文件夹路径
    app = Flask(__name__, 
                template_folder=os.path.join(basedir, 'templates'),
                static_folder=os.path.join(basedir, 'static'))
    
    # 加载配置
    app.config.from_object(config[config_name])
    
    # 初始化扩展
    db.init_app(app)
    
    # 注册蓝图
    from app.main import bp as main_bp
    app.register_blueprint(main_bp)
    
    return app
