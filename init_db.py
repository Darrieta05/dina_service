#!/usr/bin/env python
"""
Initialize the database with sample data.
Run this script to populate the database with test data.
"""

from app import app, db
from models import User, Order, Appointment
from datetime import datetime, timedelta

def init_db():
    """Initialize database with sample data"""
    with app.app_context():
        # Clear existing data
        db.drop_all()
        db.create_all()
        
        # Create sample users
        users = [
            User(name="Alice Johnson", email="alice@example.com", phone="555-0001"),
            User(name="Bob Smith", email="bob@example.com", phone="555-0002"),
            User(name="Charlie Brown", email="charlie@example.com", phone="555-0003"),
        ]
        
        for user in users:
            db.session.add(user)
        
        db.session.commit()
        
        # Create sample orders
        orders = [
            Order(user_id=1, description="Website Development", amount=5000.00, status="pending"),
            Order(user_id=1, description="Logo Design", amount=1500.00, status="completed"),
            Order(user_id=2, description="SEO Optimization", amount=2000.00, status="pending"),
            Order(user_id=3, description="Mobile App Development", amount=8000.00, status="pending"),
        ]
        
        for order in orders:
            db.session.add(order)
        
        db.session.commit()
        
        # Create sample appointments
        now = datetime.utcnow()
        appointments = [
            Appointment(
                user_id=1,
                title="Project Kickoff",
                description="Initial meeting to discuss project requirements",
                appointment_date=now + timedelta(days=1, hours=10),
                status="scheduled"
            ),
            Appointment(
                user_id=2,
                title="SEO Strategy Review",
                description="Review current SEO strategy and plan improvements",
                appointment_date=now + timedelta(days=2, hours=14),
                status="scheduled"
            ),
            Appointment(
                user_id=3,
                title="App Design Presentation",
                description="Present mockups and design for mobile app",
                appointment_date=now + timedelta(days=3, hours=11),
                status="scheduled"
            ),
        ]
        
        for appointment in appointments:
            db.session.add(appointment)
        
        db.session.commit()
        
        print("✅ Database initialized successfully!")
        print(f"   Created {len(users)} users")
        print(f"   Created {len(orders)} orders")
        print(f"   Created {len(appointments)} appointments")

if __name__ == "__main__":
    init_db()
