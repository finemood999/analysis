"""主蓝图初始化文件"""

from flask import Blueprint

# 创建蓝图
bp = Blueprint('main', __name__, url_prefix='/')

# 导入路由
from app.main import routes
