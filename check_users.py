#!/usr/bin/env python3
"""检查用户信息的脚本"""

from app.app import create_app, db
from app.models import User, Role

# 创建应用实例
app = create_app()

# 创建应用上下文
with app.app_context():
    # 查询所有用户
    users = User.query.all()
    
    print("现有用户:")
    if users:
        for user in users:
            print(f"ID: {user.id}, 用户名: {user.username}, 角色ID: {user.role_id}")
    else:
        print("没有用户")

    # 检查角色表
    roles = Role.query.all()
    print("\n现有角色:")
    for role in roles:
        print(f"ID: {role.id}, 角色名称: {role.name}, 描述: {role.description}")
