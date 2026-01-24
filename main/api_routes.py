from flask import Blueprint, request, jsonify
import sys
import os
from datetime import datetime, timedelta

# Add the parent directory to the path so we can import from database and services
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database.queries import (
    get_all_operators as get_all_operators_query,
    get_operator_by_id,
    get_all_reviews,
    get_operator_reviews,
    get_todays_orders,
    get_todays_revenue,
    get_average_rating,
    get_top_operators_by_revenue,
    get_recent_revenue_trend,
    create_operator as create_operator_query,
    update_operator as update_operator_query,
    delete_operator as delete_operator_query,
    update_operator_session_counters,
    get_operator_salary_info
)
from database.models import db, Operator, Order, Review
from admin.services import calculate_operator_salary


api_bp = Blueprint('api', __name__)


# Admin API routes
@api_bp.route('/admin/dashboard/stats', methods=['GET'])
def api_dashboard_stats():
    """Get dashboard statistics"""
    try:
        from database.queries import get_total_operators
        # Use query functions
        total_operators = get_total_operators()
        todays_orders = get_todays_orders()
        todays_revenue = get_todays_revenue()
        avg_rating = get_average_rating()
        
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


@api_bp.route('/admin/dashboard/charts', methods=['GET'])
def api_dashboard_charts():
    """Get dashboard chart data"""
    try:
        # Use query functions for revenue trend
        revenue_trend = get_recent_revenue_trend()
        dates = revenue_trend['dates']
        amounts = revenue_trend['amounts']
        
        # Use query functions for top operators
        top_operators = get_top_operators_by_revenue()
        operator_names = [op['nickname'] for op in top_operators]
        operator_values = [op['revenue'] for op in top_operators]
        
        return jsonify({
            'success': True,
            'data': {
                'revenue_trend': {
                    'dates': dates,
                    'amounts': amounts
                },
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


@api_bp.route('/admin/salary_calculation', methods=['GET'])
def api_admin_salary_calculation():
    """Get salary calculation data for all operators"""
    try:
        # Use service function to get all operators
        from admin.services import get_all_operators
        operators = get_all_operators()
        salary_data = []
        
        for operator in operators:
            salary_info = calculate_operator_salary(operator['id'])
            salary_data.append({
                'id': operator['id'],
                'nickname': operator['nickname'],
                'total_salary': salary_info['total_salary'],
                'base_pay': salary_info['base_pay'],
                'session_fee': salary_info['session_fee'],
                'tips': salary_info['tips'],
                'bonuses': salary_info['bonuses'],
                'deductions': salary_info['deductions']
            })
        
        return jsonify({
            'success': True,
            'data': salary_data
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@api_bp.route('/admin/reviews', methods=['GET'])
def api_reviews():
    """Get all reviews"""
    try:
        # Use query function to get all reviews
        reviews = get_all_reviews()
        reviews_data = []
        
        for review in reviews:
            reviews_data.append({
                'id': review.id,
                'customer_name': review.customer_name,
                'operator_nickname': review.operator.nickname,
                'rating': review.rating,
                'comment': review.comment,
                'created_at': review.created_at.isoformat() if review.created_at else None
            })
        
        return jsonify({
            'success': True,
            'data': reviews_data
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@api_bp.route('/admin/operators', methods=['GET'])
def api_admin_operators():
    """Get all operators for admin panel"""
    try:
        # Use service function
        from admin.services import get_all_operators
        operators = get_all_operators()
        operators_data = []
        
        for operator in operators:
            # Calculate salary for each operator
            salary_info = calculate_operator_salary(operator['id'])
            
            operators_data.append({
                'id': operator['id'],
                'name': operator['name'],
                'nickname': operator['nickname'],
                'avatar_url': operator['avatar_url'],
                'rank': operator['rank'],
                'price': operator['price'],
                'win_rate': operator['win_rate'],
                'kills': operator['kills'],
                'deaths': operator['deaths'],
                'assists': operator['assists'],
                'evacuations': operator['evacuations'],
                'total_sessions': operator['total_sessions'],
                'completed_sessions': operator['completed_sessions'],
                'schedule': operator['schedule'],
                'is_active': operator['is_active'],
                'salary': salary_info['total_salary']
            })
        
        return jsonify({
            'success': True,
            'data': operators_data
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@api_bp.route('/admin/operator/<int:operator_id>', methods=['GET'])
def api_admin_get_operator(operator_id):
    """Get specific operator by ID"""
    try:
        operator = get_operator_by_id(operator_id)
        if not operator:
            return jsonify({'success': False, 'error': 'Operator not found'}), 404
            
        salary_info = calculate_operator_salary(operator.id)
        
        operator_data = {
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
            'salary': salary_info['total_salary']
        }
        
        return jsonify({
            'success': True,
            'data': operator_data
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@api_bp.route('/admin/operator/<int:operator_id>', methods=['PUT'])
def api_admin_update_operator(operator_id):
    """Update specific operator by ID"""
    try:
        data = request.get_json()
        
        # Use service function to update operator
        success = update_operator_query(operator_id, data)
        if not success:
            return jsonify({'success': False, 'error': 'Operator not found'}), 404
        
        return jsonify({
            'success': True,
            'message': 'Operator updated successfully'
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@api_bp.route('/admin/operator/<int:operator_id>', methods=['DELETE'])
def api_admin_delete_operator(operator_id):
    """Delete specific operator by ID"""
    try:
        # Use service function to delete operator
        success = delete_operator_query(operator_id)
        if not success:
            return jsonify({'success': False, 'error': 'Operator not found'}), 404
        
        return jsonify({
            'success': True,
            'message': 'Operator deleted successfully'
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@api_bp.route('/admin/operator', methods=['POST'])
def api_admin_create_operator():
    """Create a new operator"""
    try:
        data = request.get_json()
        
        # Use service function to create operator
        operator_id = create_operator_query(data)
        
        return jsonify({
            'success': True,
            'message': 'Operator created successfully',
            'id': operator_id
        }), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@api_bp.route('/admin/operator/<int:operator_id>/clock_in', methods=['POST'])
def api_admin_clock_in_operator(operator_id):
    """Clock in operator"""
    try:
        # Parse duration from request
        data = request.get_json()
        duration_hours = data.get('duration', 1)
        
        # Use service function to clock in operator
        from admin.services import clock_in_operator
        success = clock_in_operator(operator_id, duration_hours)
        if not success:
            return jsonify({'success': False, 'error': 'Operator not found'}), 404
        
        return jsonify({
            'success': True,
            'message': f'Operator clocked in for {duration_hours} hours'
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@api_bp.route('/admin/operator/<int:operator_id>/clock_out', methods=['POST'])
def api_admin_clock_out_operator(operator_id):
    """Clock out operator"""
    try:
        # Use service function to clock out operator
        from admin.services import clock_out_operator
        success = clock_out_operator(operator_id)
        if not success:
            return jsonify({'success': False, 'error': 'Operator not found'}), 404
        
        return jsonify({
            'success': True,
            'message': 'Operator clocked out successfully'
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@api_bp.route('/admin/operator/<int:operator_id>/rest', methods=['POST'])
def api_admin_rest_operator(operator_id):
    """Set operator to rest"""
    try:
        # Parse duration from request
        data = request.get_json()
        duration_hours = data.get('duration', 1)
        
        # Use service function to set operator to rest
        from admin.services import set_operator_rest
        success = set_operator_rest(operator_id, duration_hours)
        if not success:
            return jsonify({'success': False, 'error': 'Operator not found'}), 404
        
        return jsonify({
            'success': True,
            'message': f'Operator set to rest for {duration_hours} hours'
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


# Client API routes
@api_bp.route('/operators', methods=['GET'])
def api_operators():
    """Get all operators"""
    try:
        # Get query parameters for filtering
        game_type = request.args.get('game_type')
        price_min = request.args.get('price_min', type=float)
        price_max = request.args.get('price_max', type=float)
        rating_min = request.args.get('rating_min', type=float)
        gender = request.args.get('gender')
        
        # Using service function to get filtered operators
        from client.services import get_filtered_operators
        
        # Format price range for service function
        price_range = None
        if price_min is not None or price_max is not None:
            price_range = (price_min or 0, price_max or float('inf'))
        
        operators = get_filtered_operators(
            game_type=game_type,
            price_range=price_range,
            rating_filter=rating_min,
            gender=gender
        )
        
        return jsonify({
            'success': True,
            'data': operators
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@api_bp.route('/operator/<int:operator_id>', methods=['GET'])
def api_get_operator(operator_id):
    """Get specific operator by ID"""
    try:
        operator = Operator.query.get_or_404(operator_id)
        
        # Calculate average rating
        avg_rating = db.session.query(db.func.avg(Review.rating)).filter(
            Review.operator_id == operator.id
        ).scalar()
        
        operator_data = {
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
            'schedule': operator.schedule,
            'is_active': operator.is_active,
            'avg_rating': float(avg_rating) if avg_rating else 0.0
        }
        
        return jsonify({
            'success': True,
            'data': operator_data
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


