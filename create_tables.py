# 手动创建数据库表
from app.app import db, create_app

app = create_app()
with app.app_context():
    # 创建所有表
    db.create_all()
    
    print("数据库表创建完成！")
    
    # 添加默认角色
    from app.models import Role
    
    # 检查是否已有角色
    if not Role.query.first():
        # 添加管理员角色
        admin_role = Role(name='管理员', description='拥有系统所有权限')
        db.session.add(admin_role)
        
        # 添加普通用户角色
        user_role = Role(name='普通用户', description='只能查看数据报表和最新报告')
        db.session.add(user_role)
        
        db.session.commit()
        print("默认角色添加完成！")
    
    # 添加默认管理员用户
    from app.models import User
    from werkzeug.security import generate_password_hash
    
    # 检查是否已有管理员
    if not User.query.filter_by(username='admin').first():
        admin_user = User(
            username='admin',
            email='admin@example.com',
            password_hash=generate_password_hash('admin123')
        )
        admin_user.role_id = Role.query.filter_by(name='管理员').first().id
        db.session.add(admin_user)
        db.session.commit()
        print("默认管理员用户添加完成！")
        print("管理员用户名: admin")
        print("管理员密码: admin123")