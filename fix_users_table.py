#!/usr/bin/env python3
"""修复users表结构的脚本"""

from app.app import db, create_app

app = create_app()

with app.app_context():
    # 获取数据库连接
    with db.engine.connect() as conn:
        # 删除旧的users表
        conn.execute(db.text("DROP TABLE IF EXISTS users;"))
        # 提交事务
        conn.commit()
    print("旧的users表已删除")
    
    # 重新创建所有表
    db.create_all()
    print("所有表已重新创建")
    
    # 添加默认管理员用户
    from app.models import User, Role
    from werkzeug.security import generate_password_hash
    
    # 检查是否已有管理员
    if not User.query.filter_by(username='admin').first():
        admin_user = User(
            username='admin',
            email='admin@example.com',
            password_hash=generate_password_hash('admin123')
        )
        
        # 获取管理员角色ID
        admin_role = Role.query.filter_by(name='管理员').first()
        if admin_role:
            admin_user.role_id = admin_role.id
        
        db.session.add(admin_user)
        db.session.commit()
        print("默认管理员用户添加完成！")
        print("管理员用户名: admin")
        print("管理员密码: admin123")
        
    print("表结构修复完成！")