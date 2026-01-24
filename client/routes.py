import sys
import os
# Add the parent directory to the path so we can import from database
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from flask import Blueprint, render_template, request, jsonify
from client.services import get_filtered_operators, get_operator_by_id
from database.models import db


client_bp = Blueprint('client', __name__)


@client_bp.route('/')
def index():
    return render_template('home.html')


@client_bp.route('/home')
def home():
    return render_template('home.html')


@client_bp.route('/center')
def center():
    return render_template('center.html')


@client_bp.route('/api/operators', methods=['GET'])
def api_operators():
    """
    API endpoint to get filtered operators.
    Accepts query parameters:
    - price_min: minimum price
    - price_max: maximum price
    - game_mode: not directly used in this model
    - is_available: 'true' or 'false' to filter by current availability
    - rank: specific rank to filter by
    """
    # Parse query parameters
    price_min = request.args.get('price_min', type=float)
    price_max = request.args.get('price_max', type=float)
    game_mode = request.args.get('game_mode')
    is_available_param = request.args.get('is_available')
    rank = request.args.get('rank')
    
    # Convert is_available parameter to boolean
    is_available = None
    if is_available_param:
        is_available = is_available_param.lower() in ['true', '1', 'yes']
    
    # Build price range tuple
    price_range = None
    if price_min is not None and price_max is not None:
        price_range = (price_min, price_max)
    elif price_min is not None:
        price_range = (price_min, float('inf'))
    elif price_max is not None:
        price_range = (0, price_max)
    
    # Call the filtering function
    operators = get_filtered_operators(
        price_range=price_range,
        game_type=game_mode,
        is_available=is_available,
        rank=rank
    )
    
    return jsonify({
        'success': True,
        'data': operators,
        'count': len(operators)
    })


@client_bp.route('/api/operator/<int:operator_id>', methods=['GET'])
def api_operator_detail(operator_id):
    """API endpoint to get detailed information about a specific operator"""
    from client.services import get_operator_detail
    
    operator_detail = get_operator_detail(operator_id)
    
    if not operator_detail:
        return jsonify({
            'success': False,
            'error': 'Operator not found'
        }), 404
    
    return jsonify({
        'success': True,
        'data': operator_detail
    })