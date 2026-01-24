"""
管理端服务模块

该模块处理所有管理端的业务逻辑和数据操作，包括操作员管理、订单处理、
收入统计和数据展示等功能。所有数据库操作都通过数据库查询原子操作实现，
确保数据一致性和安全性。
"""

from datetime import datetime, timedelta
from database.queries import (
    get_operator_by_id, get_operator_orders, get_operator_reviews,
    update_operator_session_counters, get_operator_salary_info,
    get_all_operators as get_all_operators_query, create_operator as create_operator_query,
    update_operator as update_operator_query, delete_operator as delete_operator_query,
    update_operator_stats as update_operator_stats_query, get_todays_orders,
    get_todays_revenue, get_average_rating, get_top_operators_by_revenue,
    get_recent_revenue_trend, get_all_reviews, get_total_operators,
    get_operator_achievements
)
from database.models import db, Operator, Order, Review, Achievement


def get_all_operators():
    """获取所有操作员的基本信息"""
    from database.queries import get_operator_today_revenue, get_operator_monthly_revenue
    
    operators = get_all_operators_query()
    result = []
    
    for op in operators:
        today_revenue = get_operator_today_revenue(op.id)
        monthly_revenue = get_operator_monthly_revenue(op.id)
        
        result.append({
            'id': op.id,
            'name': op.name,
            'nickname': op.nickname,
            'avatar_url': op.avatar_url,
            'rank': op.rank,
            'price': op.price,
            'win_rate': op.win_rate,
            'kills': op.kills,
            'deaths': op.deaths,
            'assists': op.assists,
            'evacuations': op.evacuations,
            'total_sessions': op.total_sessions,
            'completed_sessions': op.completed_sessions,
            'schedule': op.schedule,
            'is_active': op.is_active,
            'today_revenue': today_revenue,
            'monthly_revenue': monthly_revenue
        })
    
    return result


def get_operator_details(operator_id):
    """获取特定操作员的详细信息"""
    operator = get_operator_by_id(operator_id)
    if not operator:
        return None
    
    # 使用原子操作获取相关数据
    orders = get_operator_orders(operator_id)
    achievements = get_operator_achievements(operator_id)
    
    return {
        'id': operator.id,
        'name': operator.name,
        'nickname': operator.nickname,
        'avatar_url': operator.avatar_url,
        'rank': operator.rank,
        'price': operator.price,
        'win_rate': operator.win_rate,
        'kills': operator.kills,
        'deaths': operator.deaths,
        'assists': operator.assists,
        'evacuations': operator.evacuations,
        'total_sessions': operator.total_sessions,
        'completed_sessions': operator.completed_sessions,
        'schedule': operator.schedule,
        'is_active': operator.is_active,
        'created_at': operator.created_at,
        'orders': [
            {
                'id': order.id,
                'customer_name': order.customer_name,
                'session_date': order.session_date.isoformat() if order.session_date else None,
                'duration_hours': order.duration_hours,
                'price': order.price,
                'status': order.status,
                'notes': order.notes,
                'completed_at': order.completed_at.isoformat() if order.completed_at else None
            } for order in orders
        ],
        'achievements': [
            {
                'id': ach.id,
                'session_date': ach.session_date.isoformat() if ach.session_date else None,
                'kills': ach.kills,
                'deaths': ach.deaths,
                'assists': ach.assists,
                'evacuations': ach.evacuations,
                'notes': ach.notes
            } for ach in achievements
        ]
    }


def update_operator(operator_id, name=None, nickname=None, avatar_url=None, rank=None, price=None, win_rate=None):
    """更新操作员信息"""
    data = {}
    if name is not None:
        data['name'] = name
    if nickname is not None:
        data['nickname'] = nickname
    if avatar_url is not None:
        data['avatar_url'] = avatar_url
    if rank is not None:
        data['rank'] = rank
    if price is not None:
        data['price'] = price
    if win_rate is not None:
        data['win_rate'] = win_rate
    
    return update_operator_query(operator_id, data)


def create_operator(name, nickname, avatar_url, rank, price, win_rate=0.0):
    """创建新操作员"""
    # 生成默认时间表（初始所有时段都可用）
    default_schedule = '1' * 96
    
    data = {
        'name': name,
        'nickname': nickname,
        'avatar_url': avatar_url,
        'rank': rank,
        'price': price,
        'win_rate': win_rate,
        'schedule': default_schedule
    }
    
    operator = create_operator_query(data)
    return operator.id


def delete_operator(operator_id):
    """删除操作员"""
    from database.models import Order as OrderModel, Achievement as AchievementModel, Review as ReviewModel
    from database.queries import get_operator_by_id as get_db_operator_by_id
    
    # 先检查操作员是否存在
    operator = get_db_operator_by_id(operator_id)
    if not operator:
        return False
    
    # 删除相关的评论、订单和成就记录
    # 注意：这里直接使用模型类来删除相关记录
    ReviewModel.query.filter_by(operator_id=operator_id).delete()
    AchievementModel.query.filter_by(operator_id=operator_id).delete()
    OrderModel.query.filter_by(operator_id=operator_id).delete()
    
    # 然后删除操作员本身
    return delete_operator_query(operator_id)


def clock_in_operator(operator_id, duration_hours=1):
    """
    让操作员上班指定时长。
    将相应的时间段设置为0（不可用）。
    """
    from database.queries import get_operator_by_id as get_db_operator_by_id
    from database.models import Order as OrderModel
    
    operator = get_db_operator_by_id(operator_id)
    if not operator:
        return False
    
    # 计算当前时间索引
    now = datetime.now()
    minutes_past_midnight = now.hour * 60 + now.minute
    current_index = minutes_past_midnight // 15  # 15分钟间隔
    
    # 根据时长计算要阻塞多少个15分钟时段
    slots_to_block = int(duration_hours * 4)  # 每小时4个时段
    
    # 更新时间表字符串
    schedule_list = list(operator.schedule)
    for i in range(slots_to_block):
        idx = current_index + i
        if idx < 96:  # 不超过96个时段
            schedule_list[idx] = '0'  # 标记为不可用
    
    # 使用原子操作更新操作员时间表
    update_operator_query(operator_id, {'schedule': ''.join(schedule_list)})
    
    # 创建订单记录（直接访问数据库是可以的，因为我们需要创建新记录）
    order = OrderModel(
        operator_id=operator_id,
        customer_name="System Generated",
        session_date=now,
        duration_hours=duration_hours,
        price=operator.price * duration_hours,
        status='active'
    )
    
    db.session.add(order)
    db.session.commit()
    
    return True


def clock_out_operator(operator_id):
    """
    让操作员下班，将其订单标记为已完成。
    """
    from database.queries import get_operator_by_id as get_db_operator_by_id
    from database.models import Order as OrderModel
    
    operator = get_db_operator_by_id(operator_id)
    if not operator:
        return False
    
    # 查找此操作员的活跃订单
    active_order = OrderModel.query.filter_by(operator_id=operator_id, status='active').first()
    
    if active_order:
        # 更新订单状态为已完成
        active_order.status = 'completed'
        active_order.completed_at = datetime.now()
    
    db.session.commit()
    return True


def set_operator_rest(operator_id, rest_duration_hours=1):
    """
    设置操作员休息指定时长。
    类似于上班，但代表休息时间。
    """
    from database.queries import get_operator_by_id as get_db_operator_by_id
    
    operator = get_db_operator_by_id(operator_id)
    if not operator:
        return False
    
    # 计算当前时间索引
    now = datetime.now()
    minutes_past_midnight = now.hour * 60 + now.minute
    current_index = minutes_past_midnight // 15  # 15分钟间隔
    
    # 根据时长计算要阻塞多少个15分钟时段
    slots_to_block = int(rest_duration_hours * 4)  # 每小时4个时段
    
    # 更新时间表字符串
    schedule_list = list(operator.schedule)
    for i in range(slots_to_block):
        idx = current_index + i
        if idx < 96:  # 不超过96个时段
            schedule_list[idx] = '0'  # 标记为不可用（休息中）
    
    # 使用原子操作更新操作员时间表
    update_operator_query(operator_id, {'schedule': ''.join(schedule_list)})
    
    # 注意：我们不为休息时间创建订单
    
    db.session.commit()
    return True


def add_achievement(operator_id, session_date, kills=0, deaths=0, assists=0, evacuations=0, notes=None):
    """为操作员添加成就记录"""
    from database.models import Achievement as AchievementModel
    
    achievement = AchievementModel(
        operator_id=operator_id,
        session_date=session_date,
        kills=kills,
        deaths=deaths,
        assists=assists,
        evacuations=evacuations,
        notes=notes
    )
    
    db.session.add(achievement)
    db.session.commit()
    
    return achievement.id


def update_operator_stats(operator_id, kills=0, deaths=0, assists=0, evacuations=0):
    """更新操作员的累计统计数据"""
    return update_operator_stats_query(operator_id, kills, deaths, assists, evacuations)


def calculate_operator_salary(operator_id):
    """基于完成指标计算操作员工资"""
    return get_operator_salary_info(operator_id)