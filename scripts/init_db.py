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

from app import app as flask_app
from core import (
    db,
    User,
    Doctor,
    Clinic,
    ConsultingRoom,
    Patient,
    Order,
    Appointment,
    Ticket,
    TicketStatus,
    OAuthClient
)


def init_db():
    """Initialize database with sample data"""
    with flask_app.app_context():
        db.drop_all()
        db.create_all()

        users = [
            User(first_name="Alice", second_name=None, first_lastname="Johnson", second_lastname="Mora", email="alice@example.com", phone="555-0001"),
            User(first_name="Bob", second_name="Michael", first_lastname="Smith", second_lastname="Castro", email="bob@example.com", phone="555-0002"),
            User(first_name="Charlie", second_name=None, first_lastname="Brown", second_lastname="Vargas", email="charlie@example.com", phone="555-0003"),
            User(first_name="Diana", second_name="Maria", first_lastname="Lopez", second_lastname="Soto", email="diana@example.com", phone="555-0004"),
            User(first_name="Edward", second_name=None, first_lastname="Garcia", second_lastname="Rojas", email="edward@example.com", phone="555-0005"),
            User(first_name="Fiona", second_name="Isabel", first_lastname="Martinez", second_lastname="Diaz", email="fiona@example.com", phone="555-0006"),
        ]

        db.session.add_all(users)
        db.session.commit()

        clinics = [
            Clinic(name="Central Clinic", phone="555-1001", address="100 Main Street", is_deleted=False),
            Clinic(name="North Clinic", phone="555-1002", address="200 North Avenue", is_deleted=False),
            Clinic(name="South Clinic", phone="555-1003", address="300 South Road", is_deleted=False),
        ]

        db.session.add_all(clinics)
        db.session.commit()

        consulting_rooms = [
            ConsultingRoom(clinic_id=clinics[0].id, number=1),
            ConsultingRoom(clinic_id=clinics[1].id, number=1),
            ConsultingRoom(clinic_id=clinics[2].id, number=1),
        ]

        db.session.add_all(consulting_rooms)
        db.session.commit()

        doctors = [
            Doctor(user_id=users[0].id, clinic_id=clinics[0].id, specialization="Audiology", is_deleted=False),
            Doctor(user_id=users[1].id, clinic_id=clinics[1].id, specialization="Otolaryngology", is_deleted=False),
            Doctor(user_id=users[2].id, clinic_id=clinics[2].id, specialization="General Medicine", is_deleted=False),
        ]

        patients = [
            Patient(user_id=users[3].id),
            Patient(user_id=users[4].id),
            Patient(user_id=users[5].id),
        ]

        db.session.add_all(doctors + patients)
        db.session.commit()

        oauth_clients = []
        for user in users[:3]:
            client_id, client_secret = OAuthClient.generate_client_credentials()
            oauth_client = OAuthClient(
                user_id=user.id,
                client_id=client_id,
                client_secret_hash=OAuthClient.hash_secret(client_secret),
                client_name=f"{user.full_name}'s App",
                description=f"OAuth client for {user.email}"
            )
            db.session.add(oauth_client)
            oauth_clients.append((user, client_id, client_secret))

        db.session.commit()

        ticket_statuses = [
            TicketStatus(status="Reception", description="The order has been received"),
            TicketStatus(status="Laboratory", description="The order is being processed"),
            TicketStatus(status="Quality Control", description="The order is under final review"),
        ]

        db.session.add_all(ticket_statuses)
        db.session.commit()

        orders = [
            Order(patient_id=patients[0].id, description="Hearing aid repair", amount=500.00, status="pending"),
            Order(patient_id=patients[1].id, description="Audiometry service", amount=150.00, status="completed"),
            Order(patient_id=patients[2].id, description="Device calibration", amount=200.00, status="pending"),
        ]

        db.session.add_all(orders)
        db.session.commit()

        now = datetime.utcnow()
        appointments = [
            Appointment(
                patient_id=patients[0].id,
                doctor_id=doctors[0].id,
                room_id=consulting_rooms[0].id,
                title="Initial Evaluation",
                description="First evaluation appointment",
                date=now + timedelta(days=1, hours=10),
                status="scheduled",
                is_deleted=False
            ),
            Appointment(
                patient_id=patients[1].id,
                doctor_id=doctors[1].id,
                room_id=consulting_rooms[1].id,
                title="Follow-up Visit",
                description="Review patient progress",
                date=now + timedelta(days=2, hours=14),
                status="scheduled",
                is_deleted=False
            ),
            Appointment(
                patient_id=patients[2].id,
                doctor_id=doctors[2].id,
                room_id=consulting_rooms[2].id,
                title="Calibration Review",
                description="Review calibrated device",
                date=now + timedelta(days=3, hours=11),
                status="scheduled",
                is_deleted=True
            ),
        ]

        db.session.add_all(appointments)
        db.session.commit()

        tickets = [
            Ticket(order_id=orders[0].id, status_id=ticket_statuses[0].id, type="monitor"),
            Ticket(order_id=orders[1].id, status_id=ticket_statuses[1].id, type="test"),
            Ticket(order_id=orders[2].id, status_id=ticket_statuses[2].id, type="clinical"),
        ]

        db.session.add_all(tickets)
        db.session.commit()

        print("Database initialized successfully!")
        print(f"   Created {len(users)} users")
        print(f"   Created {len(clinics)} clinics")
        print(f"   Created {len(consulting_rooms)} consulting rooms")
        print(f"   Created {len(doctors)} doctors")
        print(f"   Created {len(patients)} patients")
        print(f"   Created {len(oauth_clients)} OAuth clients")
        print(f"   Created {len(ticket_statuses)} ticket statuses")
        print(f"   Created {len(orders)} orders")
        print(f"   Created {len(appointments)} appointments")
        print(f"   Created {len(tickets)} tickets\n")

        print("=" * 80)
        print("OAuth 2.0 CLIENT CREDENTIALS")
        print("=" * 80)
        for user, client_id, client_secret in oauth_clients:
            print(f"\nUser: {user.full_name} ({user.email})")
            print(f"  Client ID:     {client_id}")
            print(f"  Client Secret: {client_secret}")
            print("\nGet access token with:")
            print("  curl -X POST http://localhost:5000/api/auth/token \\")
            print("    -H 'Content-Type: application/x-www-form-urlencoded' \\")
            print(f"    -d 'grant_type=client_credentials&client_id={client_id}&client_secret={client_secret}'")
        print("\n" + "=" * 80)


if __name__ == "__main__":
    init_db()
