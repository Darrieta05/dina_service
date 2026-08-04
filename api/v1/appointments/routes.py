"""Appointment management routes"""
from flask import Blueprint, request, jsonify
from datetime import datetime
from core.models import db, Patient, Doctor, ConsultingRoom, Appointment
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
    
    required = ['patient_id', 'doctor_id', 'room_id', 'title', 'date']
    if not data or not all(field in data for field in required):
        return jsonify({"error": f"{', '.join(required)} are required"}), 400
    
    if not Patient.query.get(data['patient_id']):
        return jsonify({"error": "Patient not found"}), 404
    if not Doctor.query.get(data['doctor_id']):
        return jsonify({"error": "Doctor not found"}), 404
    if not ConsultingRoom.query.get(data['room_id']):
        return jsonify({"error": "Consulting room not found"}), 404
    
    try:
        appointment_date = datetime.fromisoformat(data['date'])
    except ValueError:
        return jsonify({"error": "Invalid date format (use ISO format)"}), 400
    
    appointment = Appointment(
        patient_id=data['patient_id'],
        doctor_id=data['doctor_id'],
        room_id=data['room_id'],
        title=data['title'],
        description=data.get('description'),
        date=appointment_date,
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
    if data.get('patient_id'):
        if not Patient.query.get(data['patient_id']):
            return jsonify({"error": "Patient not found"}), 404
        appointment.patient_id = data['patient_id']
    if data.get('doctor_id'):
        if not Doctor.query.get(data['doctor_id']):
            return jsonify({"error": "Doctor not found"}), 404
        appointment.doctor_id = data['doctor_id']
    if data.get('room_id'):
        if not ConsultingRoom.query.get(data['room_id']):
            return jsonify({"error": "Consulting room not found"}), 404
        appointment.room_id = data['room_id']
    if data.get('title'):
        appointment.title = data['title']
    if 'description' in data:
        appointment.description = data['description']
    if data.get('date'):
        try:
            appointment.date = datetime.fromisoformat(data['date'])
        except ValueError:
            return jsonify({"error": "Invalid date format"}), 400
    if data.get('status'):
        appointment.status = data['status']
    
    db.session.commit()
    return jsonify(appointment.to_dict())


@appointments_bp.route('/<int:appointment_id>', methods=['DELETE'])
@token_required
def delete_appointment(appointment_id, user_token=None):
    """Delete an appointment"""
    appointment = Appointment.query.get(appointment_id)
    if not appointment:
        return jsonify({"error": "Appointment not found"}), 404

    db.session.delete(appointment)
    db.session.commit()
    return jsonify({"message": "Appointment deleted successfully"}), 200
