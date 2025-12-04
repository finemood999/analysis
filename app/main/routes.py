"""主蓝图路由文件"""

from app.main import bp
from flask import render_template, jsonify, request, flash, redirect, url_for, session, g, make_response
from app.models import User, Role, SystemConfig
from app.app import db
from functools import wraps
import random
import string
from PIL import Image, ImageDraw, ImageFont
import io

def login_required(func):
    """登录装饰器"""
    @wraps(func)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('main.login'))
        return func(*args, **kwargs)
    return decorated_function

def admin_required(func):
    """管理员权限装饰器"""
    @wraps(func)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('main.login'))
        user = User.query.get(session['user_id'])
        if user.role_id != 1:
            flash('权限不足，请联系管理员', 'error')
            return redirect(url_for('main.index'))
        return func(*args, **kwargs)
    return decorated_function

@bp.before_app_request
def load_logged_in_user():
    """在请求前加载当前登录用户"""
    user_id = session.get('user_id')
    if user_id is None:
        g.user = None
    else:
        g.user = User.query.get(user_id)

@bp.route('/')
def index():
    """首页"""
    # 如果用户已登录，重定向到管理页面
    if 'user_id' in session:
        return redirect(url_for('main.admin'))
    # 否则重定向到登录页面
    return redirect(url_for('main.login'))

# 后台管理首页
@bp.route('/admin')
@login_required
def admin():
    return render_template('admin.html')

@bp.route('/login', methods=['GET', 'POST'])
def login():
    """登录页面"""
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        # 验证输入
        if not username or not password:
            flash('用户名和密码不能为空', 'error')
            return render_template('login.html')
        
        # 查询用户
        user = User.query.filter_by(username=username).first()
        
        # 验证用户和密码
        if not user or not user.verify_password(password):
            flash('用户名或密码错误', 'error')
            return render_template('login.html')
        
        # 设置session
        session.clear()
        session['user_id'] = user.id
        session['username'] = user.username
        session['role_id'] = user.role_id
        
        flash('登录成功', 'success')
        return redirect(url_for('main.index'))
    
    return render_template('login.html')

@bp.route('/captcha')
def captcha():
    """生成验证码图片"""
    # 生成4位随机验证码
    captcha_text = ''.join(random.choices(string.ascii_letters + string.digits, k=4))
    # 创建图片
    width, height = 120, 40
    image = Image.new('RGB', (width, height), color=(255, 255, 255))
    draw = ImageDraw.Draw(image)
    # 使用默认字体
    font = ImageFont.load_default()
    # 绘制验证码文本
    draw.text((10, 10), captcha_text, fill=(0, 0, 0), font=font)
    # 添加干扰点
    for _ in range(50):
        x = random.randint(0, width)
        y = random.randint(0, height)
        draw.point((x, y), fill=(0, 0, 0))
    # 保存到内存
    buffer = io.BytesIO()
    image.save(buffer, 'JPEG')
    buffer.seek(0)
    # 存储验证码到session
    session['captcha'] = captcha_text
    # 返回图片响应
    response = make_response(buffer.getvalue())
    response.headers['Content-Type'] = 'image/jpeg'
    return response

@bp.route('/logout')
def logout():
    """退出登录"""
    session.clear()
    flash('已成功退出登录', 'success')
    return redirect(url_for('main.login'))

@bp.route('/roles')
@admin_required
def roles_list():
    """角色列表页面"""
    roles = Role.query.all()
    return render_template('roles.html', roles=roles)

@bp.route('/api/roles')
@admin_required
def get_roles():
    """获取角色列表API"""
    roles = Role.query.all()
    roles_data = [{
        'id': role.id,
        'name': role.name,
        'description': role.description,
        'created_at': role.created_at.strftime('%Y-%m-%d %H:%M:%S')
    } for role in roles]
    return jsonify({
        'status': 'success',
        'data': roles_data
    })

@bp.route('/api/roles/add', methods=['POST'])
@admin_required
def add_role():
    """添加角色API"""
    try:
        data = request.get_json()
        name = data.get('name')
        description = data.get('description')
        
        if not name:
            return jsonify({
                'status': 'error',
                'message': '角色名称不能为空'
            }), 400
        
        # 检查角色名称是否已存在
        if Role.query.filter_by(name=name).first():
            return jsonify({
                'status': 'error',
                'message': '角色名称已存在'
            }), 400
        
        # 创建新角色
        role = Role(name=name, description=description)
        db.session.add(role)
        db.session.commit()
        
        return jsonify({
            'status': 'success',
            'message': '角色添加成功',
            'data': {
                'id': role.id,
                'name': role.name,
                'description': role.description
            }
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'status': 'error',
            'message': f'添加角色失败: {str(e)}'
        }), 500

# 系统设置页面
@bp.route('/settings')
@login_required
def settings():
    """系统设置页面"""
    return render_template('settings.html')

# 获取系统配置API
@bp.route('/api/system/config', methods=['GET'])
@login_required
def get_system_config():
    """获取系统配置API"""
    # 获取系统配置，如果不存在则创建默认配置
    config = SystemConfig.query.first()
    if not config:
        config = SystemConfig()
        db.session.add(config)
        db.session.commit()
    
    return jsonify({
        'status': 'success',
        'data': {
            'app_name': config.app_name,
            'logo_url': config.logo_url,
            'updated_at': config.updated_at.strftime('%Y-%m-%d %H:%M:%S')
        }
    })

# 更新系统配置API
@bp.route('/api/system/config', methods=['POST'])
@admin_required
def update_system_config():
    """更新系统配置API"""
    try:
        data = request.get_json()
        app_name = data.get('app_name')
        logo_url = data.get('logo_url')
        
        # 获取系统配置，如果不存在则创建
        config = SystemConfig.query.first()
        if not config:
            config = SystemConfig()
            db.session.add(config)
        
        # 更新配置
        if app_name:
            config.app_name = app_name
        if logo_url is not None:
            config.logo_url = logo_url
        
        db.session.commit()
        
        return jsonify({
            'status': 'success',
            'message': '系统配置更新成功',
            'data': {
                'app_name': config.app_name,
                'logo_url': config.logo_url
            }
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'status': 'error',
            'message': f'更新系统配置失败: {str(e)}'
        }), 500

@bp.route('/api/test')
def test_api():
    """测试API接口"""
    return jsonify({
        'status': 'success',
        'message': 'API接口正常工作',
        'data': {
            'framework': 'Flask',
            'database': 'SQLite',
            'frontend': 'layui'
        }
    })

@bp.route('/api/scrape')
def scrape_data():
    """数据抓取API接口"""
    try:
        # 导入抓取模块
        from app.scraper import get_baidu_search_results
        
        # 获取参数
        keyword = request.args.get('keyword', '')
        num_results = request.args.get('num', 10, type=int)
        
        # 验证参数
        if not keyword:
            return jsonify({
                'status': 'error',
                'message': '关键字不能为空'
            }), 400
        
        # 调用抓取模块
        results = get_baidu_search_results(keyword, num_results)
        
        # 构建响应数据，确保中文字段名正确显示
        response_data = {
            'status': 'success',
            'message': '数据抓取成功',
            'data': results
        }
        
        # 使用json.dumps确保中文正确显示
        from flask import make_response
        import json
        response = make_response(json.dumps(response_data, ensure_ascii=False, indent=2))
        response.headers['Content-Type'] = 'application/json; charset=utf-8'
        return response
    except Exception as e:
        response_data = {
            'status': 'error',
            'message': f'数据抓取失败: {str(e)}'
        }
        
        from flask import make_response
        import json
        response = make_response(json.dumps(response_data, ensure_ascii=False, indent=2))
        response.headers['Content-Type'] = 'application/json; charset=utf-8'
        return response, 500

@bp.route('/users')
@login_required
def users_list():
    """用户列表页面"""
    users = User.query.all()
    return render_template('users.html', users=users)

@bp.route('/api/users')
@login_required
def get_users():
    """获取用户列表API"""
    users = User.query.all()
    users_data = [{
        'id': user.id,
        'username': user.username,
        'email': user.email,
        'role_name': user.role.name if user.role else '未知',
        'created_at': user.created_at.strftime('%Y-%m-%d %H:%M:%S')
    } for user in users]
    return jsonify({
        'status': 'success',
        'data': users_data
    })

@bp.route('/api/users/add', methods=['POST'])
@login_required
def add_user():
    """添加用户API"""
    try:
        data = request.get_json()
        username = data.get('username')
        email = data.get('email')
        
        if not username or not email:
            return jsonify({
                'status': 'error',
                'message': '用户名和邮箱不能为空'
            }), 400
        
        # 检查用户名是否已存在
        if User.query.filter_by(username=username).first():
            return jsonify({
                'status': 'error',
                'message': '用户名已存在'
            }), 400
        
        # 检查邮箱是否已存在
        if User.query.filter_by(email=email).first():
            return jsonify({
                'status': 'error',
                'message': '邮箱已存在'
            }), 400
        
        # 创建新用户
        user = User(username=username, email=email)
        db.session.add(user)
        db.session.commit()
        
        return jsonify({
            'status': 'success',
            'message': '用户添加成功',
            'data': {
                'id': user.id,
                'username': user.username,
                'email': user.email
            }
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'status': 'error',
            'message': f'添加用户失败: {str(e)}'
        }), 500

# 数据采集管理页面
@bp.route('/scraping')
@login_required
def scraping():
    return render_template('scraping.html')

# 创建采集任务API
@bp.route('/api/scraping/tasks', methods=['POST'])
@login_required
def create_scraping_task():
    try:
        data = request.get_json()
        keyword = data.get('keyword')
        source = data.get('source', 'baidu')
        num_results = int(data.get('num_results', 30))
        max_pages = int(data.get('max_pages', 5))
        
        # 验证条件：除新华网外，其他数据源必须提供采集关键词
        if not keyword and source != 'xinhua':
            return jsonify({
                'status': 'error',
                'message': '除新华网外，其他数据源必须提供采集关键词'
            }), 400
        
        # 创建新的采集任务
        task = ScrapingTask(
            user_id=session['user_id'],
            keyword=keyword,
            source=source,
            status='pending',
            progress=0
        )
        db.session.add(task)
        db.session.commit()
        
        # 启动异步采集任务
        start_scraping_task(task.id, keyword, source, num_results, max_pages)
        
        return jsonify({
            'status': 'success',
            'message': '采集任务创建成功并开始执行',
            'data': {
                'task_id': task.id
            }
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'status': 'error',
            'message': f'创建采集任务失败: {str(e)}'
        }), 500

# 获取采集任务状态API
@bp.route('/api/scraping/tasks/<int:task_id>')
@login_required
def get_scraping_task(task_id):
    try:
        task = ScrapingTask.query.filter_by(id=task_id, user_id=session['user_id']).first()
        
        if not task:
            return jsonify({
                'status': 'error',
                'message': '采集任务不存在'
            }), 404
        
        return jsonify({
            'status': 'success',
            'data': {
                'id': task.id,
                'keyword': task.keyword,
                'status': task.status,
                'progress': task.progress,
                'total_items': task.total_items,
                'completed_items': task.completed_items,
                'created_at': task.created_at.strftime('%Y-%m-%d %H:%M:%S'),
                'updated_at': task.updated_at.strftime('%Y-%m-%d %H:%M:%S')
            }
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'获取采集任务失败: {str(e)}'
        }), 500

# 获取采集结果API
@bp.route('/api/scraping/results/<int:task_id>')
@login_required
def get_scraping_results(task_id):
    try:
        # 验证任务是否存在且属于当前用户
        task = ScrapingTask.query.filter_by(id=task_id, user_id=session['user_id']).first()
        
        if not task:
            return jsonify({
                'status': 'error',
                'message': '采集任务不存在'
            }), 404
        
        results = ScrapingResult.query.filter_by(task_id=task_id).all()
        results_data = [{
            'id': result.id,
            'title': result.title,
            'source': result.source,
            'url': result.url,
            'cover_image': result.cover_image,
            'summary': result.summary,
            'deep_scraped': result.deep_scraped,
            'stored': result.stored,
            'created_at': result.created_at.strftime('%Y-%m-%d %H:%M:%S')
        } for result in results]
        
        return jsonify({
            'status': 'success',
            'data': results_data
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'获取采集结果失败: {str(e)}'
        }), 500

# 深度采集API
@bp.route('/api/scraping/deep-scrape/<int:result_id>', methods=['POST'])
@login_required
def deep_scrape(result_id):
    try:
        result = ScrapingResult.query.get(result_id)
        
        if not result:
            return jsonify({
                'status': 'error',
                'message': '采集结果不存在'
            }), 404
        
        # 检查该结果是否属于当前用户的任务
        task = ScrapingTask.query.filter_by(id=result.task_id, user_id=session['user_id']).first()
        if not task:
            return jsonify({
                'status': 'error',
                'message': '无权限访问此数据'
            }), 403
        
        # 调用深度采集函数
        run_deep_scraping_task(result_id)
        
        return jsonify({
            'status': 'success',
            'message': '深度采集完成'
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'status': 'error',
            'message': f'深度采集失败: {str(e)}'
        }), 500

# 存储采集结果到数据库API（单个和批量）
@bp.route('/api/scraping/store', methods=['POST'])
@login_required
def store_scraping_results():
    try:
        data = request.get_json()
        result_ids = data.get('result_ids', [])
        
        if not result_ids:
            return jsonify({
                'status': 'error',
                'message': '请选择要存储的数据'
            }), 400
        
        # 批量更新状态
        results = ScrapingResult.query.filter(
            ScrapingResult.id.in_(result_ids)
        ).all()
        
        # 验证所有结果是否属于当前用户的任务
        for result in results:
            task = ScrapingTask.query.filter_by(id=result.task_id, user_id=session['user_id']).first()
            if not task:
                return jsonify({
                    'status': 'error',
                    'message': '无权限访问部分数据'
                }), 403
        
        # 更新存储状态
        for result in results:
            result.stored = True
        
        db.session.commit()
        
        return jsonify({
            'status': 'success',
            'message': f'成功存储{len(results)}条数据'
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'status': 'error',
            'message': f'存储数据失败: {str(e)}'
        }), 500

# 导入需要的模型和模块
from app.models import ScrapingTask, ScrapingResult, DeepScrapingResult
from app.scraper import start_scraping_task, run_deep_scraping_task
