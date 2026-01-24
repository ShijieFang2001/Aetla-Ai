import os
import sys
from datetime import datetime, timedelta
from random import randint, choice, sample
from faker import Faker
from sqlalchemy.sql import func

# Add the parent directory to the path so we can import from database.models
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database.models import db, Operator, Order, Review, Achievement


fake = Faker()


def create_app():
    """Simple app factory for database operations"""
    from flask import Flask
    import os
    # Use absolute path to ensure we're using the same database file
    db_path = os.path.abspath(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'instance', 'tactical_hub.db'))
    app = Flask(__name__)
    app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{db_path}'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    
    db.init_app(app)
    return app


def generate_schedule():
    """
    Generate a 96-character string representing 24 hours in 15-minute intervals.
    '1' means available, '0' means occupied.
    Start with mostly available (about 70% available)
    """
    schedule = []
    for _ in range(96):
        # 70% chance of being available ('1'), 30% chance of being busy ('0')
        schedule.append('1' if randint(1, 100) <= 70 else '0')
    return ''.join(schedule)


def generate_operator_data():
    """Generate 20 tactical operators with realistic data"""
    ranks = [
        "Recruit", "Private", "Private First Class", "Lance Corporal",
        "Corporal", "Sergeant", "Staff Sergeant", "Gunnery Sergeant",
        "Master Sergeant", "First Sergeant", "Master Gunnery Sergeant",
        "Sergeant Major", "Warrant Officer", "Chief Warrant Officer",
        "Second Lieutenant", "First Lieutenant", "Captain",
        "Major", "Lieutenant Colonel", "Colonel", "Brigadier General",
        "Major General", "Lieutenant General", "General"
    ]
    
    nicknames = [
        "Ghost", "Reaper", "Viper", "Raven", "Hawk", "Wolf", 
        "Falcon", "Saber", "Blade", "Storm", "Titan", "Phantom",
        "Shadow", "Cobra", "Scorpion", "Panther", "Eagle", "Bear",
        "Tiger", "Lion", "Rhino", "Hornet", "Valkyrie", "Spectre",
        "Spartan", "Ninja", "Samurai", "Warrior", "Sentinel", "Guardian"
    ]
    
    operators = []
    
    for i in range(20):
        name = fake.name()
        nickname = choice(nicknames)
        rank = choice(ranks)
        price = round(fake.random.uniform(30, 150), 2)  # Price between 30-150
        
        # Calculate win rate based on some factors
        win_rate = round(fake.random.uniform(60, 95), 2)
        
        operator = Operator(
            name=name,
            nickname=nickname,
            avatar_url=fake.image_url(200, 200),
            rank=rank,
            price=price,
            win_rate=win_rate,
            kills=randint(100, 1000),
            deaths=randint(20, 200),
            assists=randint(50, 500),
            evacuations=randint(80, 800),
            total_sessions=randint(50, 500),
            schedule=generate_schedule()
        )
        operators.append(operator)
    
    return operators


def generate_order_data(operators):
    """Generate 10-20 orders per operator over the past 30 days"""
    orders = []
    
    for operator in operators:
        num_orders = randint(10, 20)  # 10-20 orders per operator
        
        for _ in range(num_orders):
            # Random date in the last 30 days
            days_ago = randint(0, 30)
            session_date = datetime.now() - timedelta(days=days_ago)
            
            # Random duration between 1-4 hours
            duration = randint(1, 4)
            
            # Calculate price based on operator's base price and duration
            price = round(operator.price * duration, 2)
            
            # Random status: completed, pending, or active
            status_options = ['completed', 'completed', 'completed', 'pending', 'active']  # Weight towards completed
            status = choice(status_options)
            
            order = Order(
                operator=operator,
                customer_name=fake.name(),
                session_date=session_date,
                duration_hours=duration,
                price=price,
                status=status,
                notes=fake.sentence(nb_words=10) if fake.boolean(chance_of_getting_true=70) else None
            )
            
            # Set completed_at if status is completed
            if status == 'completed':
                order.completed_at = session_date + timedelta(hours=duration)
            
            orders.append(order)
    
    return orders


def generate_review_data(operators):
    """Generate 10 realistic reviews"""
    reviews = []
    
    review_comments = [
        "带飞稳健，撤离点战神",
        "战术意识超强，完美配合",
        "操作犀利，教学认真",
        "经验丰富，耐心指导",
        "执行力强，团队配合佳",
        "反应迅速，定位精准",
        "策略清晰，节奏把控好",
        "枪法准，身法灵活",
        "指挥能力强，分工明确",
        "心态稳，关键时刻不掉链子"
    ]
    
    for _ in range(10):
        operator = choice(operators)
        rating = randint(4, 5)  # Mostly high ratings
        comment = choice(review_comments)
        
        # Random date in the last 30 days
        days_ago = randint(0, 30)
        created_at = datetime.now() - timedelta(days=days_ago)
        
        review = Review(
            operator=operator,
            customer_name=fake.name(),
            rating=rating,
            comment=comment,
            is_verified=True,
            created_at=created_at
        )
        reviews.append(review)
    
    return reviews


def generate_achievement_data(operators):
    """Generate achievement data based on operators' activity"""
    achievements = []
    
    for operator in operators:
        # Generate 5-15 achievements per operator
        num_achievements = randint(5, 15)
        
        for _ in range(num_achievements):
            # Random date in the last 30 days
            days_ago = randint(0, 30)
            session_date = datetime.now() - timedelta(days=days_ago)
            
            # Generate KDA stats
            kills = randint(5, 25)
            deaths = randint(1, 8)
            assists = randint(2, 15)
            evacuations = choice([0, 1])  # Either evacuated successfully (1) or not (0)
            
            achievement = Achievement(
                operator=operator,
                session_date=session_date,
                kills=kills,
                deaths=deaths,
                assists=assists,
                evacuations=evacuations,
                notes=fake.sentence(nb_words=8) if fake.boolean(chance_of_getting_true=60) else None
            )
            achievements.append(achievement)
    
    return achievements


def init_db():
    """Initialize the database with sample data"""
    app = create_app()
    
    with app.app_context():
        # Create all tables
        db.create_all()
        
        # Check if data already exists
        existing_operators = Operator.query.count()
        if existing_operators > 0:
            print(f"Database already has {existing_operators} operators. Skipping initialization.")
            return
        
        print("Generating operator data...")
        operators = generate_operator_data()
        db.session.add_all(operators)
        db.session.commit()
        print(f"Added {len(operators)} operators to database.")
        
        print("Generating order data...")
        orders = generate_order_data(operators)
        db.session.add_all(orders)
        db.session.commit()
        print(f"Added {len(orders)} orders to database.")
        
        print("Generating review data...")
        reviews = generate_review_data(operators)
        db.session.add_all(reviews)
        db.session.commit()
        print(f"Added {len(reviews)} reviews to database.")
        
        print("Generating achievement data...")
        achievements = generate_achievement_data(operators)
        db.session.add_all(achievements)
        db.session.commit()
        print(f"Added {len(achievements)} achievements to database.")
        
        print("Database initialized successfully!")


if __name__ == "__main__":
    init_db()