"""Doctor management routes"""
from flask import Blueprint, request, jsonify
from core.models import db, User, Doctor, Clinic
from core.auth import token_required


doctors_bp = Blueprint('doctors', __name__, url_prefix='/api/doctors')


@doctors_bp.route('', methods=['POST'])
@token_required
def create_doctor(user_token=None):
    data = request.get_json(silent=True)
    if not data:
        return jsonify({'error': 'Request body is required'}), 400

    required = ['first_name', 'first_lastname', 'second_lastname',
                'email', 'clinic_id', 'specialization']
    missing = [field for field in required if not data.get(field)]
    if missing:
        return jsonify({'error': f"{', '.join(missing)} are required"}), 400

    if User.query.filter_by(email=data['email']).first():
        return jsonify({'error': 'Email already exists'}), 409

    clinic = Clinic.query.get(data['clinic_id'])
    if not clinic:
        return jsonify({'error': 'Clinic not found'}), 404

    user = User(
        first_name=data['first_name'], second_name=data.get('second_name'),
        first_lastname=data['first_lastname'],
        second_lastname=data['second_lastname'], email=data['email'],
        phone=data.get('phone')
    )

    db.session.add(user)
    db.session.flush()
    doctor = Doctor(user_id=user.id, clinic_id=clinic.id,
                    specialization=data['specialization'])
    db.session.add(doctor)
    db.session.commit()

    return jsonify(doctor.to_dict()), 201


@doctors_bp.route('', methods=['GET'])
@token_required
def get_doctors(user_token=None):
    doctors = Doctor.query.filter_by(is_deleted=False).all()
    return jsonify({'doctors': [doctor.to_dict() for doctor in doctors],
                    'count': len(doctors)}), 200


@doctors_bp.route('/<int:doctor_id>', methods=['GET'])
@token_required
def get_doctor(doctor_id, user_token=None):
    doctor = Doctor.query.filter_by(id=doctor_id, is_deleted=False).first()
    if not doctor:
        return jsonify({'error': 'Doctor not found'}), 404
    return jsonify(doctor.to_dict()), 200


@doctors_bp.route('/<int:doctor_id>', methods=['PUT'])
@token_required
def update_doctor(doctor_id, user_token=None):
    doctor = Doctor.query.filter_by(id=doctor_id, is_deleted=False).first()
    if not doctor:
        return jsonify({'error': 'Doctor not found'}), 404

    data = request.get_json(silent=True)
    if not data:
        return jsonify({'error': 'Request body is required'}), 400

    user = doctor.user
    if 'first_name' in data:
        user.first_name = data['first_name']
    if 'second_name' in data:
        user.second_name = data['second_name']
    if 'first_lastname' in data:
        user.first_lastname = data['first_lastname']
    if 'second_lastname' in data:
        user.second_lastname = data['second_lastname']
    if 'phone' in data:
        user.phone = data['phone']
    if 'email' in data:
        existing_user = User.query.filter_by(email=data['email']).first()
        if existing_user and existing_user.id != user.id:
            return jsonify({'error': 'Email already exists'}), 409
        user.email = data['email']
    if 'specialization' in data:
        doctor.specialization = data['specialization']
    if 'clinic_id' in data:
        clinic = Clinic.query.get(data['clinic_id'])
        if not clinic:
            return jsonify({'error': 'Clinic not found'}), 404
        doctor.clinic_id = clinic.id

    db.session.commit()
    return jsonify(doctor.to_dict()), 200


@doctors_bp.route('/<int:doctor_id>/', methods=['DELETE'])
@token_required
def soft_delete_doctor(doctor_id, user_token=None):
    doctor = Doctor.query.filter_by(id=doctor_id, is_deleted=False).first()
    if not doctor:
        return jsonify({'error': 'Doctor not found'}), 404

    doctor.is_deleted = True
    db.session.commit()
    return jsonify({'message': 'Doctor deleted successfully'}), 200
