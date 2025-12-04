"""应用启动脚本"""

from app.app import create_app, db
from app.config import Config

app = create_app()

# 在应用上下文中创建数据库表
with app.app_context():
    db.create_all()

if __name__ == "__main__":
    app.run(host=Config.HOST, port=Config.PORT)
