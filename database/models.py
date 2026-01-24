"""
数据库模型定义模块

该模块定义了应用程序的核心数据模型，包括操作员、订单、评价和成就。
使用SQLAlchemy ORM进行数据库操作，支持操作员调度、订单管理和绩效跟踪功能。
"""

from flask_sqlalchemy import SQLAlchemy
from datetime import datetime


# 初始化数据库实例
db = SQLAlchemy()


class Operator(db.Model):
    """
    操作员模型 - 表示战术平台上的操作员实体
    
    该模型包含操作员的基本信息、绩效数据、时间表和状态信息。
    时间表使用96位字符串表示一天内96个15分钟时间段的可用性（1表示可用，0表示不可用）
    """
    # 主键 - 操作员唯一标识符
    id = db.Column(db.Integer, primary_key=True)
    
    # 基本信息
    name = db.Column(db.String(100), nullable=False)  # 操作员真实姓名
    nickname = db.Column(db.String(100), nullable=False)  # 操作员昵称
    avatar_url = db.Column(db.String(200))  # 头像URL
    
    # 职级和定价信息
    rank = db.Column(db.String(50), nullable=False)  # 军衔等级，如 "Private", "Corporal", "Sergeant" 等
    price = db.Column(db.Float, nullable=False)  # 每次会话价格
    
    # 统计数据
    win_rate = db.Column(db.Float)  # 胜率百分比
    kills = db.Column(db.Integer, default=0)  # 击杀数
    deaths = db.Column(db.Integer, default=0)  # 死亡数
    assists = db.Column(db.Integer, default=0)  # 助攻数
    evacuations = db.Column(db.Integer, default=0)  # 成功救援次数
    
    # 会话统计
    total_sessions = db.Column(db.Integer, default=0)  # 总会话数
    completed_sessions = db.Column(db.Integer, default=0)  # 已完成会话数
    
    # 调度信息
    schedule = db.Column(db.String(96), nullable=False)  # 96位字符串，表示15分钟时间间隔的可用性
    is_active = db.Column(db.Boolean, default=True)  # 是否活跃
    
    # 创建时间
    created_at = db.Column(db.DateTime, default=datetime.utcnow)  # 创建时间

    # 关系定义
    orders = db.relationship('Order', backref='operator', lazy=True)  # 订单关系
    reviews = db.relationship('Review', backref='operator', lazy=True)  # 评价关系
    achievements = db.relationship('Achievement', backref='operator', lazy=True)  # 成就关系

    def __repr__(self):
        """返回操作员的字符串表示"""
        return f'<Operator {self.name} ({self.nickname})>'


class Order(db.Model):
    """
    订单模型 - 表示客户与操作员之间的预约订单
    
    该模型记录了订单的详细信息，包括客户、操作员、时间、价格和状态。
    支持多种订单状态：待处理、进行中、已完成、已取消
    """
    # 主键 - 订单唯一标识符
    id = db.Column(db.Integer, primary_key=True)
    
    # 外键 - 关联操作员
    operator_id = db.Column(db.Integer, db.ForeignKey('operator.id'), nullable=False)
    
    # 订单基本信息
    customer_name = db.Column(db.String(100), nullable=False)  # 客户姓名
    session_date = db.Column(db.DateTime, nullable=False)  # 会话日期时间
    
    # 会话参数
    duration_hours = db.Column(db.Integer, default=1)  # 会话持续时间（小时）
    price = db.Column(db.Float, nullable=False)  # 收费价格
    
    # 订单状态
    status = db.Column(db.String(20), default='pending')  # 状态：待处理、进行中、已完成、已取消
    
    # 附加信息
    notes = db.Column(db.Text)  # 备注
    created_at = db.Column(db.DateTime, default=datetime.utcnow)  # 创建时间
    completed_at = db.Column(db.DateTime)  # 完成时间

    def __repr__(self):
        """返回订单的字符串表示"""
        return f'<Order {self.id} for {self.operator.nickname}>'


class Review(db.Model):
    """
    评价模型 - 表示客户对操作员的评价
    
    该模型记录了客户对操作员服务的评价，包括星级评分和文字评论。
    支持验证购买标志，确保评价的真实性。
    """
    # 主键 - 评价唯一标识符
    id = db.Column(db.Integer, primary_key=True)
    
    # 外键 - 关联操作员
    operator_id = db.Column(db.Integer, db.ForeignKey('operator.id'), nullable=False)
    
    # 评价基本信息
    customer_name = db.Column(db.String(100), nullable=False)  # 客户姓名
    rating = db.Column(db.Integer, nullable=False)  # 星级评分（1-5星）
    comment = db.Column(db.Text)  # 评价内容
    
    # 验证信息
    is_verified = db.Column(db.Boolean, default=False)  # 是否已验证购买
    created_at = db.Column(db.DateTime, default=datetime.utcnow)  # 创建时间

    def __repr__(self):
        """返回评价的字符串表示"""
        return f'<Review {self.rating} stars for {self.operator.nickname}>'


class Achievement(db.Model):
    """
    成就模型 - 记录操作员在特定会话中的表现数据
    
    该模型用于追踪操作员在单次会话中的具体表现指标，
    如击杀数、死亡数、助攻数和救援数等统计数据。
    """
    # 主键 - 成就唯一标识符
    id = db.Column(db.Integer, primary_key=True)
    
    # 外键 - 关联操作员
    operator_id = db.Column(db.Integer, db.ForeignKey('operator.id'), nullable=False)
    
    # 会话信息
    session_date = db.Column(db.DateTime, nullable=False)  # 会话日期时间
    
    # 表现统计数据
    kills = db.Column(db.Integer, default=0)  # 击杀数
    deaths = db.Column(db.Integer, default=0)  # 死亡数
    assists = db.Column(db.Integer, default=0)  # 助攻数
    evacuations = db.Column(db.Integer, default=0)  # 救援数
    
    # 附加信息
    notes = db.Column(db.Text)  # 备注
    created_at = db.Column(db.DateTime, default=datetime.utcnow)  # 创建时间

    def __repr__(self):
        """返回成就的字符串表示"""
        return f'<Achievement for {self.operator.nickname}>'