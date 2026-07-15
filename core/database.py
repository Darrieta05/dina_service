"""
Database initialization and management
"""
from core.models import db


def init_db(app):
    """Initialize the database with the Flask app"""
    db.init_app(app)
    
    with app.app_context():
        db.create_all()
    
    return db


def reset_db(app):
    """Drop all tables and recreate them (use with caution!)"""
    with app.app_context():
        db.drop_all()
        db.create_all()
