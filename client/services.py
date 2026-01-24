from datetime import datetime, timedelta
from database.queries import (
    get_all_operators as get_all_operators_query,
    get_operator_by_id,
    get_operator_reviews,
    get_all_reviews,
    get_recent_revenue_trend,
    get_top_operators_by_revenue,
    get_total_operators,
    get_todays_orders,
    get_todays_revenue,
    get_average_rating,
    get_operator_achievements
)
from database.models import db, Operator, Review


def get_filtered_operators(game_type=None, price_range=None, rating_filter=None, gender=None, is_available=None, rank=None):
    """
    Get filtered operators based on various criteria
    """
    operators = get_all_operators_query()
    
    # Apply filters
    if game_type and game_type != 'all':
        # In a real implementation, we'd filter by game type
        # For now, we'll return all operators
        pass
    
    if price_range:
        min_price, max_price = price_range
        operators = [op for op in operators if min_price <= op.price <= max_price]
    
    if rating_filter and rating_filter != 'any':
        # Filter by rating (using avg_rating which is calculated below)
        # For now, we'll filter based on win_rate as a proxy for rating
        if rating_filter == 'high':
            operators = [op for op in operators if op.win_rate >= 80]
        elif rating_filter == 'medium':
            operators = [op for op in operators if 50 <= op.win_rate < 80]
        elif rating_filter == 'low':
            operators = [op for op in operators if op.win_rate < 50]
    
    if gender and gender != 'any':
        # In a real implementation, we'd filter by gender
        # For now, we'll return all operators since gender isn't stored in the model
        pass
    
    if is_available is not None:
        # Filter by availability (based on schedule)
        # Check if the current time slot is available (assuming current time slot is the first slot for simplicity)
        # In a real implementation, we'd check the current time slot in the schedule
        if is_available:
            # Return operators who have at least one available slot (value '1' in schedule)
            operators = [op for op in operators if '1' in op.schedule]
        else:
            # Return operators who have no available slots (all values are '0' in schedule)
            operators = [op for op in operators if '1' not in op.schedule]
    
    if rank:
        operators = [op for op in operators if op.rank.lower() == rank.lower()]
    
    # Add average rating to each operator
    result = []
    for operator in operators:
        # Calculate average rating for each operator
        reviews = get_operator_reviews(operator.id)
        avg_rating = sum(review.rating for review in reviews) / len(reviews) if reviews else 0
        
        operator_dict = {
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
            'avg_rating': round(avg_rating, 2)
        }
        result.append(operator_dict)
    
    return result


def get_operator_detail(operator_id):
    """
    Get detailed information for a specific operator
    """
    operator = get_operator_by_id(operator_id)
    if not operator:
        return None
    
    # Get reviews and achievements for this operator
    reviews = get_operator_reviews(operator_id)
    achievements = get_operator_achievements(operator_id)
    
    # Calculate average rating
    avg_rating = sum(review.rating for review in reviews) / len(reviews) if reviews else 0
    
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
        'reviews': [
            {
                'id': review.id,
                'customer_name': review.customer_name,
                'rating': review.rating,
                'comment': review.comment,
                'created_at': review.created_at.isoformat() if review.created_at else None
            } for review in reviews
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
        ],
        'avg_rating': round(avg_rating, 2)
    }


def get_dashboard_stats():
    """
    Get dashboard statistics for the client
    """
    total_operators = get_total_operators()
    avg_rating = get_average_rating()
    
    # Get top-rated operators
    top_operators = get_all_operators_query()
    top_operators.sort(key=lambda x: x.win_rate, reverse=True)
    top_operators = top_operators[:5]  # Get top 5
    
    # Prepare top operators data
    top_operators_data = []
    for op in top_operators:
        reviews = get_operator_reviews(op.id)
        avg_op_rating = sum(review.rating for review in reviews) / len(reviews) if reviews else 0
        
        top_operators_data.append({
            'id': op.id,
            'nickname': op.nickname,
            'win_rate': op.win_rate,
            'avg_rating': round(avg_op_rating, 2)
        })
    
    return {
        'total_operators': total_operators,
        'avg_rating': avg_rating,
        'top_operators': top_operators_data
    }