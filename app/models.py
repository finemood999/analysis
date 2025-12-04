"""数据库模型文件"""

from app.app import db
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime

class Role(db.Model):
    """角色模型"""
    __tablename__ = 'roles'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), unique=True, nullable=False, comment='角色名称')
    description = db.Column(db.String(200), nullable=True, comment='角色描述')
    created_at = db.Column(db.DateTime, default=datetime.utcnow, comment='创建时间')
    users = db.relationship('User', backref='role', lazy=True)
    
    def __repr__(self):
        return f'<Role {self.name}>'

# 系统配置模型
class SystemConfig(db.Model):
    __tablename__ = 'system_config'
    id = db.Column(db.Integer, primary_key=True)
    app_name = db.Column(db.String(100), default='政企智能舆情分析报告生成智能体应用系统')
    logo_url = db.Column(db.String(200), default='')
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class User(db.Model):
    """用户模型"""
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role_id = db.Column(db.Integer, db.ForeignKey('roles.id'), default=1, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    @property
    def password(self):
        """获取密码属性"""
        raise AttributeError('password is not a readable attribute')
    
    @password.setter
    def password(self, password):
        """设置密码属性，自动加密"""
        self.password_hash = generate_password_hash(password)
    
    def verify_password(self, password):
        """验证密码"""
        return check_password_hash(self.password_hash, password)
    
    def __repr__(self):
        return f'<User {self.username}>'

class ScrapingTask(db.Model):
    """采集任务表"""
    __tablename__ = 'scraping_tasks'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, comment='创建用户ID')
    keyword = db.Column(db.String(200), nullable=True, comment='采集关键词或需求')
    source = db.Column(db.String(50), default='baidu', nullable=False, comment='数据源(baidu/xinhua)')
    status = db.Column(db.Enum('pending', 'running', 'completed', 'failed'), default='pending', nullable=False, comment='任务状态')
    progress = db.Column(db.Integer, default=0, comment='采集进度(0-100)')
    total_items = db.Column(db.Integer, default=0, comment='总采集项数')
    completed_items = db.Column(db.Integer, default=0, comment='已完成采集项数')
    created_at = db.Column(db.DateTime, default=datetime.utcnow, comment='创建时间')
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment='更新时间')
    
    # 关系
    results = db.relationship('ScrapingResult', backref='task', lazy=True, cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<ScrapingTask {self.keyword}>'

class ScrapingResult(db.Model):
    """采集结果表"""
    __tablename__ = 'scraping_results'
    
    id = db.Column(db.Integer, primary_key=True)
    task_id = db.Column(db.Integer, db.ForeignKey('scraping_tasks.id'), nullable=False, comment='任务ID')
    title = db.Column(db.String(200), nullable=False, comment='标题')
    source = db.Column(db.String(100), nullable=True, comment='来源')
    url = db.Column(db.String(500), nullable=False, comment='原地址')
    cover_image = db.Column(db.String(500), nullable=True, comment='封面图片URL')
    summary = db.Column(db.Text, nullable=True, comment='内容摘要')
    deep_scraped = db.Column(db.Boolean, default=False, nullable=False, comment='是否已深度采集')
    stored = db.Column(db.Boolean, default=False, nullable=False, comment='是否已存储到数据库')
    created_at = db.Column(db.DateTime, default=datetime.utcnow, comment='创建时间')
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment='更新时间')
    
    # 关系
    deep_result = db.relationship('DeepScrapingResult', backref='base_result', lazy=True, uselist=False, cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<ScrapingResult {self.title}>'

class DeepScrapingResult(db.Model):
    """深度采集结果表"""
    __tablename__ = 'deep_scraping_results'
    
    id = db.Column(db.Integer, primary_key=True)
    result_id = db.Column(db.Integer, db.ForeignKey('scraping_results.id'), nullable=False, unique=True, comment='基础采集结果ID')
    full_content = db.Column(db.Text, nullable=True, comment='完整内容')
    additional_data = db.Column(db.JSON, nullable=True, comment='额外采集的数据(JSON格式)')
    images = db.Column(db.JSON, nullable=True, comment='图片列表(JSON格式)')
    videos = db.Column(db.JSON, nullable=True, comment='视频列表(JSON格式)')
    created_at = db.Column(db.DateTime, default=datetime.utcnow, comment='创建时间')
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment='更新时间')
    
    def __repr__(self):
        return f'<DeepScrapingResult {self.result_id}>'

# 在应用启动时创建所有表
# with app.app_context():
#     db.create_all()
