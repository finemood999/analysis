#!/usr/bin/env python3
"""检查数据库内容的脚本"""

import sys
import os

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.abspath('.'))

print("脚本开始执行...")

from app.app import create_app, db
from app.models import User, Role, SystemConfig
from sqlalchemy import inspect

# 使用app.py中的create_app函数创建应用实例
app = create_app()

print("Flask应用创建完成")

# 初始化数据库
with app.app_context():
    print("进入应用上下文")
    
    try:
        # 使用inspect模块获取所有表名
        print("数据库中的表:")
        inspector = inspect(db.engine)
        tables = inspector.get_table_names()
        print(tables)
        
        # 直接尝试查询users表，不检查表是否存在
        print("\nusers表内容:")
        try:
            users = User.query.all()
            print(f"找到 {len(users)} 个用户")
            for user in users:
                print(f"用户ID: {user.id}, 用户名: {user.username}, 邮箱: {user.email}, 角色ID: {user.role_id}")
        except Exception as e:
            print(f"查询users表时出错: {str(e)}")
        
        # 直接尝试查询roles表
        print("\nroles表内容:")
        try:
            roles = Role.query.all()
            print(f"找到 {len(roles)} 个角色")
            for role in roles:
                print(f"角色ID: {role.id}, 角色名: {role.name}, 描述: {role.description}")
        except Exception as e:
            print(f"查询roles表时出错: {str(e)}")
        
        print("\n数据库查询完成")
    except Exception as e:
        print(f"数据库操作错误: {str(e)}")
        import traceback
        traceback.print_exc()

print("脚本执行完成")