#!/usr/bin/env python
"""
Initialize the database with sample data.
Run this script to populate the database with test data.
"""

import sys
from pathlib import Path
from datetime import datetime, timedelta


PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from core import db, User, OAuthClient
from core.models import Order, Appointment, Ticket, TicketState
from app import app as flask_app


def init_db():
    """Initialize database with sample data"""
    with flask_app.app_context():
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
        
        # Create OAuth clients for first two users
        oauth_clients = []
        for i, user in enumerate(users[:2], 1):
            client_id, client_secret = OAuthClient.generate_client_credentials()
            oauth_client = OAuthClient(
                user_id=user.id,
                client_id=client_id,
                client_secret_hash=OAuthClient.hash_secret(client_secret),
                client_name=f"{user.name}'s App",
                description=f"OAuth client for {user.email}"
            )
            db.session.add(oauth_client)
            oauth_clients.append((user, client_id, client_secret))
        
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
        
        # Create sample ticket states
        ticket_states = [
            TicketState(status="Recepción", description="¡Hemos recibido tu audífono!"),
            TicketState(status="Despacho (a clínica)", description="¡En camino a nuestros expertos!"),
            TicketState(status="Laboratorio", description="¡Estamos trabajando en tu audífono!"),
            TicketState(status="Inventario", description="¡Preparando lo mejor para vos!"),
            TicketState(status="Control de Calidad", description="¡Casi listo para regresar a vos!"),
            TicketState(status="Recepción (regreso)", description="¡De vuelta a tu clínica!"),
        ]

        for ticket_state in ticket_states:
            db.session.add(ticket_state)

        db.session.commit()

        print("✅ Database initialized successfully!")
        print(f"   Created {len(users)} users")
        print(f"   Created {len(orders)} orders")
        print(f"   Created {len(appointments)} appointments")
        print(f"   Created {len(ticket_states)} ticket states")
        print(f"   Created {len(oauth_clients)} OAuth clients\n")
        
        # Display OAuth credentials
        print("=" * 80)
        print("🔐 OAuth 2.0 CLIENT CREDENTIALS")
        print("=" * 80)
        for user, client_id, client_secret in oauth_clients:
            print(f"\nUser: {user.name} ({user.email})")
            print(f"  Client ID:     {client_id}")
            print(f"  Client Secret: {client_secret}")
            print(f"\nGet access token with:")
            print(f"  curl -X POST http://localhost:5000/api/auth/token \\")
            print(f"    -H 'Content-Type: application/x-www-form-urlencoded' \\")
            print(f"    -d 'grant_type=client_credentials&client_id={client_id}&client_secret={client_secret}'")
        print("\n" + "=" * 80)


if __name__ == "__main__":
    init_db()
