import sys
import os
# Add the parent directory to the path so we can import from database
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from flask import Blueprint, render_template, request, jsonify, redirect, url_for
from admin.services import (
    get_all_operators, get_operator_details, update_operator, create_operator, 
    delete_operator, clock_in_operator, clock_out_operator, set_operator_rest,
    add_achievement, update_operator_stats
)
from database.models import db, Operator, Review, Order
from datetime import datetime, timedelta


admin_bp = Blueprint('admin', __name__)


@admin_bp.route('/')
def index():
    return render_template('dashboard.html')


@admin_bp.route('/dashboard')
def dashboard():
    return render_template('dashboard.html')


@admin_bp.route('/operators')
def operators():
    return render_template('operators.html')


@admin_bp.route('/api/operators', methods=['GET'])
def api_operators():
    """Get all operators"""
    operators = get_all_operators()
    return jsonify({
        'success': True,
        'data': operators,
        'count': len(operators)
    })


# For direct API access without admin prefix
from flask import Blueprint

# Create a separate API blueprint for admin APIs accessible without prefix
admin_api_bp = Blueprint('admin_api', __name__)


@admin_api_bp.route('/api/operators', methods=['GET'])
def api_operators_standalone():
    """Get all operators - standalone API"""
    operators = get_all_operators()
    return jsonify({
        'success': True,
        'data': operators,
        'count': len(operators)
    })


@admin_bp.route('/api/operator/<int:operator_id>', methods=['GET'])
def api_operator_detail(operator_id):
    """Get detailed information for a specific operator"""
    operator = get_operator_details(operator_id)
    
    if not operator:
        return jsonify({
            'success': False,
            'error': 'Operator not found'
        }), 404
    
    return jsonify({
        'success': True,
        'data': operator
    })


@admin_bp.route('/api/operator', methods=['POST'])
def api_create_operator():
    """Create a new operator"""
    data = request.get_json()
    
    required_fields = ['name', 'nickname', 'rank', 'price']
    for field in required_fields:
        if field not in data:
            return jsonify({
                'success': False,
                'error': f'Missing required field: {field}'
            }), 400
    
    try:
        operator_id = create_operator(
            name=data['name'],
            nickname=data['nickname'], 
            avatar_url=data.get('avatar_url', ''),
            rank=data['rank'],
            price=float(data['price']),
            win_rate=float(data.get('win_rate', 0.0))
        )
        
        return jsonify({
            'success': True,
            'message': 'Operator created successfully',
            'operator_id': operator_id
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@admin_bp.route('/api/operator/<int:operator_id>', methods=['PUT'])
def api_update_operator(operator_id):
    """Update an existing operator"""
    data = request.get_json()
    
    try:
        success = update_operator(
            operator_id=operator_id,
            name=data.get('name'),
            nickname=data.get('nickname'),
            avatar_url=data.get('avatar_url'),
            rank=data.get('rank'),
            price=data.get('price'),
            win_rate=data.get('win_rate')
        )
        
        if success:
            return jsonify({
                'success': True,
                'message': 'Operator updated successfully'
            })
        else:
            return jsonify({
                'success': False,
                'error': 'Operator not found'
            }), 404
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@admin_bp.route('/api/operator/<int:operator_id>', methods=['DELETE'])
def api_delete_operator(operator_id):
    """Delete an operator"""
    try:
        success = delete_operator(operator_id)
        
        if success:
            return jsonify({
                'success': True,
                'message': 'Operator deleted successfully'
            })
        else:
            return jsonify({
                'success': False,
                'error': 'Operator not found'
            }), 404
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@admin_bp.route('/api/operator/<int:operator_id>/clock_in', methods=['POST'])
def api_clock_in_operator(operator_id):
    """Clock in an operator"""
    data = request.get_json()
    duration_hours = data.get('duration_hours', 1)
    
    try:
        success = clock_in_operator(operator_id, duration_hours)
        
        if success:
            return jsonify({
                'success': True,
                'message': 'Operator clocked in successfully'
            })
        else:
            return jsonify({
                'success': False,
                'error': 'Operator not found'
            }), 404
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@admin_bp.route('/api/operator/<int:operator_id>/clock_out', methods=['POST'])
def api_clock_out_operator(operator_id):
    """Clock out an operator"""
    try:
        success = clock_out_operator(operator_id)
        
        if success:
            return jsonify({
                'success': True,
                'message': 'Operator clocked out successfully'
            })
        else:
            return jsonify({
                'success': False,
                'error': 'Operator not found'
            }), 404
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@admin_bp.route('/api/operator/<int:operator_id>/rest', methods=['POST'])
def api_set_operator_rest(operator_id):
    """Set operator to rest mode"""
    data = request.get_json()
    rest_duration_hours = data.get('duration_hours', 1)
    
    try:
        success = set_operator_rest(operator_id, rest_duration_hours)
        
        if success:
            return jsonify({
                'success': True,
                'message': 'Operator set to rest successfully'
            })
        else:
            return jsonify({
                'success': False,
                'error': 'Operator not found'
            }), 404
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@admin_bp.route('/api/operator/<int:operator_id>/achievement', methods=['POST'])
def api_add_achievement(operator_id):
    """Add an achievement for an operator"""
    data = request.get_json()
    
    required_fields = ['session_date']
    for field in required_fields:
        if field not in data:
            return jsonify({
                'success': False,
                'error': f'Missing required field: {field}'
            }), 400
    
    try:
        achievement_id = add_achievement(
            operator_id=operator_id,
            session_date=data['session_date'],
            kills=data.get('kills', 0),
            deaths=data.get('deaths', 0),
            assists=data.get('assists', 0),
            evacuations=data.get('evacuations', 0),
            notes=data.get('notes')
        )
        
        # Optionally update operator stats
        update_operator_stats(
            operator_id=operator_id,
            kills=data.get('kills', 0),
            deaths=data.get('deaths', 0),
            assists=data.get('assists', 0),
            evacuations=data.get('evacuations', 0)
        )
        
        return jsonify({
            'success': True,
            'message': 'Achievement added successfully',
            'achievement_id': achievement_id
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@admin_bp.route('/api/reviews', methods=['GET'])
def api_reviews():
    """Get all reviews"""
    reviews = Review.query.all()
    result = []
    
    for review in reviews:
        result.append({
            'id': review.id,
            'operator_id': review.operator_id,
            'operator_nickname': review.operator.nickname if review.operator else 'Unknown',
            'customer_name': review.customer_name,
            'rating': review.rating,
            'comment': review.comment,
            'is_verified': review.is_verified,
            'created_at': review.created_at.isoformat() if review.created_at else None
        })
    
    return jsonify({
        'success': True,
        'data': result,
        'count': len(result)
    })


@admin_bp.route('/api/reviews', methods=['POST'])
def api_create_review():
    """Create a new review"""
    data = request.get_json()
    
    required_fields = ['operator_id', 'customer_name', 'rating', 'comment']
    for field in required_fields:
        if field not in data:
            return jsonify({
                'success': False,
                'error': f'Missing required field: {field}'
            }), 400
    
    try:
        review = Review(
            operator_id=data['operator_id'],
            customer_name=data['customer_name'],
            rating=int(data['rating']),
            comment=data['comment'],
            is_verified=data.get('is_verified', False)
        )
        
        db.session.add(review)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Review created successfully',
            'review_id': review.id
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@admin_bp.route('/api/reviews/<int:review_id>', methods=['PUT'])
def api_update_review(review_id):
    """Update a review"""
    data = request.get_json()
    
    try:
        review = Review.query.get(review_id)
        if not review:
            return jsonify({
                'success': False,
                'error': 'Review not found'
            }), 404
        
        if 'rating' in data:
            review.rating = int(data['rating'])
        if 'comment' in data:
            review.comment = data['comment']
        if 'is_verified' in data:
            review.is_verified = data['is_verified']
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Review updated successfully'
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@admin_bp.route('/api/reviews/<int:review_id>', methods=['DELETE'])
def api_delete_review(review_id):
    """Delete a review"""
    try:
        review = Review.query.get(review_id)
        if not review:
            return jsonify({
                'success': False,
                'error': 'Review not found'
            }), 404
        
        db.session.delete(review)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Review deleted successfully'
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


# Dashboard APIs
@admin_bp.route('/api/dashboard/stats', methods=['GET'])
def api_dashboard_stats():
    """Get dashboard statistics"""
    try:
        # Total operators
        total_operators = Operator.query.count()
        
        # Today's orders
        today = datetime.now().date()
        todays_orders = Order.query.filter(
            db.func.date(Order.session_date) == today,
            Order.status == 'completed'
        ).count()
        
        # Today's revenue
        todays_revenue = db.session.query(db.func.sum(Order.price)).filter(
            db.func.date(Order.session_date) == today,
            Order.status == 'completed'
        ).scalar() or 0.0
        
        # Average rating
        avg_rating = db.session.query(db.func.avg(Review.rating)).scalar()
        
        return jsonify({
            'success': True,
            'data': {
                'total_operators': total_operators,
                'todays_orders': todays_orders,
                'todays_revenue': float(todays_revenue),
                'avg_rating': float(avg_rating) if avg_rating else 0.0
            }
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@admin_bp.route('/api/dashboard/charts', methods=['GET'])
def api_dashboard_charts():
    """Get data for dashboard charts"""
    try:
        from database.queries import get_daily_revenue_trend, get_hourly_revenue_trend, get_top_operators_by_revenue
        
        # Get daily revenue trend using atomic operation
        daily_revenue_data = get_daily_revenue_trend(days=30)
        
        # Get hourly revenue trend using atomic operation
        hourly_revenue_data = get_hourly_revenue_trend(hours=24)
        
        # Get operator contribution using atomic operation
        top_operators = get_top_operators_by_revenue(limit=8)
        operator_names = [op['nickname'] for op in top_operators]
        operator_values = [op['revenue'] for op in top_operators]
        
        return jsonify({
            'success': True,
            'data': {
                'daily_revenue_trend': daily_revenue_data,
                'hourly_revenue_trend': hourly_revenue_data,
                'operator_contribution': {
                    'operators': operator_names,
                    'values': operator_values
                }
            }
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


# Salary calculation algorithm
@admin_bp.route('/api/salary/calculate', methods=['GET'])
def api_calculate_salary():
    """Calculate salary based on completion metrics"""
    try:
        # Get current month's completed orders
        today = datetime.now()
        start_of_month = today.replace(day=1)
        
        # Count completed orders for the month
        monthly_completed_orders = Order.query.filter(
            db.func.date(Order.session_date) >= start_of_month.date(),
            Order.status == 'completed'
        ).count()
        
        # Salary calculation algorithm
        # If monthly_completed_orders < 100: salary = monthly_completed_orders * 5
        # If monthly_completed_orders >= 100: salary = monthly_completed_orders * 8
        if monthly_completed_orders < 100:
            salary = monthly_completed_orders * 5
        else:
            salary = monthly_completed_orders * 8
        
        return jsonify({
            'success': True,
            'data': {
                'monthly_completed_orders': monthly_completed_orders,
                'salary': salary
            }
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500