"""Appointment management routes"""
from flask import Blueprint, request, jsonify
from datetime import datetime
from core.models import db, User, Appointment
from core.auth import token_required

appointments_bp = Blueprint('appointments', __name__, url_prefix='/api/appointments')


@appointments_bp.route('', methods=['GET'])
@token_required
def get_appointments(user_token=None):
    """Get all appointments"""
    appointments = Appointment.query.all()
    return jsonify({
        "appointments": [a.to_dict() for a in appointments],
        "count": len(appointments)
    })


@appointments_bp.route('', methods=['POST'])
@token_required
def create_appointment(user_token=None):
    """Create a new appointment"""
    data = request.get_json()
    
    required = ['user_id', 'title', 'appointment_date']
    if not data or not all(field in data for field in required):
        return jsonify({"error": f"{', '.join(required)} are required"}), 400
    
    if not User.query.get(data['user_id']):
        return jsonify({"error": "User not found"}), 404
    
    try:
        appointment_date = datetime.fromisoformat(data['appointment_date'])
    except ValueError:
        return jsonify({"error": "Invalid appointment_date format (use ISO format)"}), 400
    
    appointment = Appointment(
        user_id=data['user_id'],
        title=data['title'],
        description=data.get('description'),
        appointment_date=appointment_date,
        status=data.get('status', 'scheduled')
    )
    
    db.session.add(appointment)
    db.session.commit()
    
    return jsonify(appointment.to_dict()), 201


@appointments_bp.route('/<int:appointment_id>', methods=['GET'])
@token_required
def get_appointment(appointment_id, user_token=None):
    """Get a specific appointment by ID"""
    appointment = Appointment.query.get(appointment_id)
    if appointment:
        return jsonify(appointment.to_dict())
    return jsonify({"error": "Appointment not found"}), 404


@appointments_bp.route('/<int:appointment_id>', methods=['PUT'])
@token_required
def update_appointment(appointment_id, user_token=None):
    """Update an appointment"""
    appointment = Appointment.query.get(appointment_id)
    if not appointment:
        return jsonify({"error": "Appointment not found"}), 404
    
    data = request.get_json()
    if data.get('title'):
        appointment.title = data['title']
    if data.get('description'):
        appointment.description = data['description']
    if data.get('appointment_date'):
        try:
            appointment.appointment_date = datetime.fromisoformat(data['appointment_date'])
        except ValueError:
            return jsonify({"error": "Invalid appointment_date format"}), 400
    if data.get('status'):
        appointment.status = data['status']
    
    db.session.commit()
    return jsonify(appointment.to_dict())
