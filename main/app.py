from flask import Flask, render_template
from jinja2 import BaseLoader
import sys
import os

# Add the parent directory to the path so we can import from client and admin
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from client.routes import client_bp
from admin.routes import admin_bp
from .api_routes import api_bp


def create_app():
    # Get the absolute path to the main directory
    main_dir = os.path.abspath(os.path.dirname(__file__))
    templates_dir = os.path.join(main_dir, 'templates')
    
    app = Flask(__name__, template_folder=templates_dir)
    
    # Configure multiple template directories
    from jinja2 import FileSystemLoader, ChoiceLoader
    
    # Define template directories
    main_loader = FileSystemLoader(os.path.join(main_dir, 'templates'))
    admin_loader = FileSystemLoader(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'admin', 'templates'))
    client_loader = FileSystemLoader(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'client', 'templates'))
    
    # Combine loaders
    app.jinja_loader = ChoiceLoader([main_loader, admin_loader, client_loader])
    app.config['SECRET_KEY'] = 'your-secret-key-here'
    
    # Import database models and initialize
    from database.models import db
    # Use absolute path to ensure we're using the same database file
    db_path = os.path.abspath(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'instance', 'tactical_hub.db'))
    app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{db_path}'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    db.init_app(app)
    
    # Register blueprints
    app.register_blueprint(client_bp, url_prefix='/client')
    app.register_blueprint(admin_bp, url_prefix='/admin')
    app.register_blueprint(api_bp)  # API routes without prefix
    
    # Initialize database with sample data if needed
    with app.app_context():
        db.create_all()
        # Try to initialize sample data
        try:
            from database import init_db
            init_db.init_db()
        except Exception as e:
            print(f"Error initializing sample data: {e}")
    
    # Root route to serve the portal
    @app.route('/')
    def portal():
        return render_template('portal.html')
    
    return app


if __name__ == '__main__':
    app = create_app()
    app.run(debug=True, host='0.0.0.0', port=5100)
