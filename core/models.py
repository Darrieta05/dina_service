"""
Database models for Dina Service
"""
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import secrets
import hashlib

db = SQLAlchemy()


class User(db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    first_name = db.Column(db.String(100), nullable=False)
    second_name = db.Column(db.String(100))
    first_lastname = db.Column(db.String(100), nullable=False)
    second_lastname = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    phone = db.Column(db.String(20))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    patient = db.relationship('Patient', backref='user', lazy=True, cascade='all, delete-orphan', uselist=False)
    doctor = db.relationship('Doctor', backref='user', lazy=True, cascade='all, delete-orphan', uselist=False)
    oauth_clients = db.relationship('OAuthClient', backref='user', lazy=True, cascade='all, delete-orphan')

    @property
    def full_name(self):
        names = [self.first_name, self.second_name, self.first_lastname, self.second_lastname]
        return ' '.join(name for name in names if name)

    def to_dict(self):
        return {
            'id': self.id,
            'first_name': self.first_name,
            'second_name': self.second_name,
            'first_lastname': self.first_lastname,
            'second_lastname': self.second_lastname,
            'email': self.email,
            'phone': self.phone,
            'created_at': self.created_at.isoformat()
        }


class Clinic(db.Model):
    __tablename__ = 'clinics'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(20))
    address = db.Column(db.String(255), nullable=False)
    is_deleted = db.Column(db.Boolean, default=False, nullable=False)

    doctors = db.relationship('Doctor', backref='clinic', lazy=True, cascade='all, delete-orphan')
    consulting_rooms = db.relationship('ConsultingRoom', backref='clinic', lazy=True, cascade='all, delete-orphan')

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'phone': self.phone,
            'address': self.address,
            'is_deleted': self.is_deleted
        }


class ConsultingRoom(db.Model):
    __tablename__ = 'consulting_rooms'
    __table_args__ = (
        db.UniqueConstraint('clinic_id', 'number', name='uq_consulting_room_clinic_number'),
    )

    id = db.Column(db.Integer, primary_key=True)
    clinic_id = db.Column(db.Integer, db.ForeignKey('clinics.id'), nullable=False)
    number = db.Column(db.Integer, nullable=False)

    appointments = db.relationship('Appointment', backref='room', lazy=True)

    def to_dict(self):
        return {
            'id': self.id,
            'clinic_id': self.clinic_id,
            'number': self.number
        }


class Doctor(db.Model):
    __tablename__ = 'doctors'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, unique=True)
    clinic_id = db.Column(db.Integer, db.ForeignKey('clinics.id'), nullable=False)
    specialization = db.Column(db.String(100), nullable=False)
    is_deleted = db.Column(db.Boolean, default=False, nullable=False)

    appointments = db.relationship('Appointment', backref='doctor', lazy=True, cascade='all, delete-orphan')

    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'clinic_id': self.clinic_id,
            'specialization': self.specialization,
            'doctor_name': self.user.full_name,
            'is_deleted': self.is_deleted
        }


class Patient(db.Model):
    __tablename__ = 'patients'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, unique=True)
    is_deleted = db.Column(db.Boolean, default=False, nullable=False)

    appointments = db.relationship('Appointment', backref='patient', lazy=True, cascade='all, delete-orphan')
    orders = db.relationship('Order', backref='patient', lazy=True, cascade='all, delete-orphan')

    def to_dict(self):
        return {
            'id': self.id,
            'patient_name': self.user.full_name,
            'is_deleted': self.is_deleted
        }


class Appointment(db.Model):
    __tablename__ = 'appointments'

    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey('patients.id'), nullable=False)
    doctor_id = db.Column(db.Integer, db.ForeignKey('doctors.id'), nullable=False)
    room_id = db.Column(db.Integer, db.ForeignKey('consulting_rooms.id'), nullable=False)
    title = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    date = db.Column(db.DateTime, nullable=False)
    status = db.Column(db.String(50), default='scheduled')
    is_deleted = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'patient_id': self.patient_id,
            'doctor_id': self.doctor_id,
            'room_id': self.room_id,
            'title': self.title,
            'description': self.description,
            'date': self.date.isoformat(),
            'status': self.status,
            'created_at': self.created_at.isoformat()
        }


class Order(db.Model):
    __tablename__ = 'orders'

    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey('patients.id'), nullable=False)
    description = db.Column(db.String(255), nullable=False)
    amount = db.Column(db.Numeric(8, 2), nullable=False)
    status = db.Column(db.String(50), default='pending')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    tickets = db.relationship('Ticket', backref='order', lazy=True, cascade='all, delete-orphan')

    def to_dict(self):
        return {
            'id': self.id,
            'patient_id': self.patient_id,
            'description': self.description,
            'amount': float(self.amount),
            'status': self.status,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }


class TicketStatus(db.Model):
    __tablename__ = 'ticket_statuses'

    id = db.Column(db.Integer, primary_key=True)
    status = db.Column(db.String(100), nullable=False, unique=True)
    description = db.Column(db.String(255), nullable=False)
    is_archived = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    tickets = db.relationship('Ticket', backref='ticket_status', lazy=True)

    def to_dict(self):
        return {
            'id': self.id,
            'status': self.status,
            'description': self.description,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }


class Ticket(db.Model):
    __tablename__ = 'tickets'

    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey('orders.id'), nullable=False)
    status_id = db.Column(db.Integer, db.ForeignKey('ticket_statuses.id'), nullable=False)
    type = db.Column(db.String(50), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'order_id': self.order_id,
            'status_id': self.status_id,
            'type': self.type,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }


class OAuthClient(db.Model):
    __tablename__ = 'oauth_clients'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    client_id = db.Column(db.String(128), unique=True, nullable=False)
    client_secret_hash = db.Column(db.String(256), nullable=False)
    client_name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    @staticmethod
    def generate_client_credentials():
        """Generate new client_id and client_secret"""
        client_id = 'client_' + secrets.token_urlsafe(32)
        client_secret = secrets.token_urlsafe(48)
        return client_id, client_secret

    @staticmethod
    def hash_secret(secret):
        """Hash the client secret"""
        return hashlib.sha256(secret.encode()).hexdigest()

    def verify_secret(self, secret):
        """Verify if the provided secret matches the hash"""
        return self.client_secret_hash == self.hash_secret(secret)

    def to_dict(self, include_secret=False):
        """Convert to dictionary"""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'client_id': self.client_id,
            'client_name': self.client_name,
            'description': self.description,
            'created_at': self.created_at.isoformat()
        }

    def to_dict_with_secret(self, client_secret):
        """Include secret only on first creation"""
        data = self.to_dict()
        data['client_secret'] = client_secret
        data['note'] = 'Store the client_secret securely. It will not be shown again.'
        return data
