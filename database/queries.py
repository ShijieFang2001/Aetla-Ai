"""数据库查询原子操作模块"""

from .models import db, Operator, Order, Review, Achievement
from sqlalchemy import func
from datetime import datetime, timedelta


def get_all_operators():
    """获取所有操作员"""
    return Operator.query.all()


def get_operator_by_id(operator_id):
    """根据ID获取操作员"""
    return Operator.query.get(operator_id)


def get_active_operators():
    """获取活跃操作员"""
    return Operator.query.filter_by(is_active=True).all()


def create_operator(data):
    """创建新操作员"""
    new_operator = Operator(
        name=data.get('name', 'Unknown'),
        nickname=data.get('nickname', 'Anonymous'),
        avatar_url=data.get('avatar_url'),
        rank=data.get('rank', 'Recruit'),
        price=data.get('price', 50.0),
        win_rate=data.get('win_rate', 0.0),
        kills=data.get('kills', 0),
        deaths=data.get('deaths', 0),
        assists=data.get('assists', 0),
        evacuations=data.get('evacuations', 0),
        total_sessions=data.get('total_sessions', 0),
        completed_sessions=data.get('completed_sessions', 0),
        schedule=data.get('schedule', '0' * 96),
        is_active=data.get('is_active', True)
    )
    db.session.add(new_operator)
    db.session.commit()
    return new_operator


def update_operator(operator_id, data):
    """更新操作员信息"""
    operator = get_operator_by_id(operator_id)
    if not operator:
        return None
    
    for key, value in data.items():
        if hasattr(operator, key):
            setattr(operator, key, value)
    db.session.commit()
    return operator


def delete_operator(operator_id):
    """删除操作员"""
    operator = get_operator_by_id(operator_id)
    if not operator:
        return False
    
    db.session.delete(operator)
    db.session.commit()
    return True


def get_total_operators():
    """获取操作员总数"""
    return Operator.query.count()


def get_todays_orders():
    """获取今日订单"""
    today = datetime.now().date()
    return Order.query.filter(
        func.date(Order.session_date) == today,
        Order.status == 'completed'
    ).count()


def get_todays_revenue():
    """获取今日收入"""
    today = datetime.now().date()
    revenue = db.session.query(func.sum(Order.price)).filter(
        func.date(Order.session_date) == today,
        Order.status == 'completed'
    ).scalar() or 0.0
    return float(revenue)


def get_average_rating():
    """获取平均评分"""
    avg_rating = db.session.query(func.avg(Review.rating)).scalar()
    return float(avg_rating) if avg_rating else 0.0


def get_top_operators_by_revenue(limit=5):
    """获取营收最高的前N名操作员"""
    top_operators = db.session.query(
        Operator.nickname,
        func.sum(Order.price).label('revenue')
    ).join(Order, Operator.id == Order.operator_id).filter(
        Order.status == 'completed'
    ).group_by(Operator.id).order_by(func.sum(Order.price).desc()).limit(limit).all()
    
    return [{'nickname': op.nickname, 'revenue': float(op.revenue)} for op in top_operators]


def get_operator_reviews(operator_id):
    """获取指定操作员的评价"""
    return Review.query.filter_by(operator_id=operator_id).all()


def get_all_reviews():
    """获取所有评价"""
    return Review.query.join(Operator).join(Order).all()


def get_operator_orders(operator_id):
    """获取指定操作员的订单"""
    return Order.query.filter_by(operator_id=operator_id).all()


def get_recent_revenue_trend(days=7):
    """获取最近收入趋势"""
    dates = []
    amounts = []
    for i in range(days):
        date = datetime.now().date() - timedelta(days=i)
        dates.append(date.strftime('%m-%d'))
        
        daily_revenue = db.session.query(func.sum(Order.price)).filter(
            func.date(Order.session_date) == date,
            Order.status == 'completed'
        ).scalar() or 0.0
        amounts.append(float(daily_revenue))
    
    dates.reverse()
    amounts.reverse()
    return {'dates': dates, 'amounts': amounts}


def update_operator_session_counters(operator_id, duration_hours=1):
    """更新操作员会话计数器"""
    operator = get_operator_by_id(operator_id)
    if not operator:
        return False
    
    operator.total_sessions += 1
    operator.completed_sessions += 1
    db.session.commit()
    return True


def update_operator_stats(operator_id, kills=0, deaths=0, assists=0, evacuations=0):
    """更新操作员统计信息"""
    operator = get_operator_by_id(operator_id)
    if not operator:
        return False
    
    operator.kills += kills
    operator.deaths += deaths
    operator.assists += assists
    operator.evacuations += evacuations
    operator.total_sessions += 1
    
    # 重新计算胜率（如果可能的话）
    if operator.total_sessions > 0:
        # 简单计算 - 在真实应用中这会更复杂
        operator.win_rate = round(((operator.kills + operator.evacuations) / operator.total_sessions) * 10, 2)
    
    db.session.commit()
    return True


def get_operator_salary_info(operator_id):
    """获取操作员薪资信息（需要额外计算）"""
    operator = get_operator_by_id(operator_id)
    if not operator:
        return None
    
    # 计算基于订单的薪资信息
    orders = get_operator_orders(operator_id)
    total_revenue = sum(order.price for order in orders if order.status == 'completed')
    
    # 基础薪资计算（这里简化处理）
    base_pay = operator.total_sessions * 10  # 每次会话基础费用10元
    session_fee = total_revenue * 0.2  # 20%的提成
    tips = operator.total_sessions * 5  # 每次会话5元小费
    
    # 计算奖金和扣除项（简化处理）
    bonuses = operator.evacuations * 2  # 每次成功撤离2元奖金
    deductions = operator.deaths * 1  # 每次死亡扣除1元
    
    total_salary = base_pay + session_fee + tips + bonuses - deductions
    
    return {
        'total_salary': round(total_salary, 2),
        'base_pay': round(base_pay, 2),
        'session_fee': round(session_fee, 2),
        'tips': round(tips, 2),
        'bonuses': round(bonuses, 2),
        'deductions': round(deductions, 2)
    }


def get_operator_achievements(operator_id):
    """获取指定操作员的成就"""
    from .models import Achievement
    return Achievement.query.filter_by(operator_id=operator_id).all()


def get_all_achievements():
    """获取所有成就"""
    from .models import Achievement
    return Achievement.query.all()


def get_daily_revenue_trend(days=30):
    """获取每日收入趋势"""
    from sqlalchemy import func
    from datetime import datetime, timedelta
    
    thirty_days_ago = datetime.now() - timedelta(days=days)
    daily_revenue_data = db.session.query(
        func.date(Order.session_date).label('date'),
        func.sum(Order.price).label('revenue')
    ).filter(
        Order.session_date >= thirty_days_ago,
        Order.status == 'completed'
    ).group_by(func.date(Order.session_date)).order_by(func.date(Order.session_date)).all()
    
    # Prepare daily revenue trend data
    daily_dates = []
    daily_amounts = []
    for date, revenue in daily_revenue_data:
        if isinstance(date, str):
            daily_dates.append(date)
        else:
            daily_dates.append(date.strftime('%Y-%m-%d'))
        daily_amounts.append(float(revenue) if revenue else 0.0)
    
    # Fill in missing dates with 0 revenue
    all_daily_dates = []
    all_daily_amounts = []
    current_date = thirty_days_ago.date()
    end_date = datetime.now().date()
    
    while current_date <= end_date:
        date_str = current_date.strftime('%Y-%m-%d')
        if date_str in daily_dates:
            idx = daily_dates.index(date_str)
            all_daily_dates.append(date_str)
            all_daily_amounts.append(daily_amounts[idx])
        else:
            all_daily_dates.append(date_str)
            all_daily_amounts.append(0.0)
        current_date += timedelta(days=1)
    
    return {'dates': all_daily_dates, 'amounts': all_daily_amounts}


def get_hourly_revenue_trend(hours=24):
    """获取每小时收入趋势"""
    from sqlalchemy import func
    from datetime import datetime, timedelta
    
    twenty_four_hours_ago = datetime.now() - timedelta(hours=hours)
    # For SQLite compatibility, extract hour using strftime
    hourly_revenue_data = db.session.query(
        func.strftime('%H', Order.session_date).cast(db.Integer).label('hour'),
        func.sum(Order.price).label('revenue')
    ).filter(
        Order.session_date >= twenty_four_hours_ago,
        Order.status == 'completed'
    ).group_by(func.strftime('%H', Order.session_date)).order_by(func.strftime('%H', Order.session_date)).all()
    
    # Prepare hourly revenue trend data
    all_hourly_hours = []
    all_hourly_amounts = []
    # Initialize with 0 for all 24 hours
    for hour in range(24):
        all_hourly_hours.append(f"{hour:02d}:00")
        all_hourly_amounts.append(0.0)
    
    # Fill in actual data
    for hour_str, revenue in hourly_revenue_data:
        hour = int(hour_str) if hour_str else 0
        all_hourly_amounts[hour] = float(revenue) if revenue else 0.0
    
    return {'hours': all_hourly_hours, 'amounts': all_hourly_amounts}


def get_operator_today_revenue(operator_id):
    """获取操作员今日收入"""
    from sqlalchemy import func
    from datetime import datetime
    
    today = datetime.now().date()
    revenue = db.session.query(func.sum(Order.price)).filter(
        Order.operator_id == operator_id,
        func.date(Order.session_date) == today,
        Order.status == 'completed'
    ).scalar() or 0.0
    return float(revenue)


def get_operator_monthly_revenue(operator_id):
    """获取操作员本月收入"""
    from sqlalchemy import func
    from datetime import datetime
    
    today = datetime.now()
    start_of_month = today.replace(day=1).date()
    revenue = db.session.query(func.sum(Order.price)).filter(
        Order.operator_id == operator_id,
        func.date(Order.session_date) >= start_of_month,
        Order.status == 'completed'
    ).scalar() or 0.0
    return float(revenue)