"""Patient management routes"""
from flask import Blueprint, request, jsonify

from core.models import db, User, Patient
from core.auth import token_required


patients_bp = Blueprint('patients', __name__, url_prefix='/api/patients')


@patients_bp.route('', methods=['POST'])
@token_required
def create_patient(user_token=None):
    data = request.get_json()

    if not data:
        return jsonify({'error': 'Request body is required'}), 400

    required = ['first_name', 'first_lastname', 'second_lastname', 'email']

    missing = [field for field in required if not data.get(field)]
    if missing:
        return jsonify({'error': f"{', '.join(missing)} are required"}), 400

    if User.query.filter_by(email=data['email']).first():
        return jsonify({'error': 'Email already exists'}), 409

    user = User(
        first_name=data['first_name'],
        second_name=data.get('second_name'),
        first_lastname=data['first_lastname'],
        second_lastname=data['second_lastname'],
        email=data['email'],
        phone=data.get('phone')
    )

    db.session.add(user)
    db.session.flush()

    patient = Patient(user_id=user.id)
    db.session.add(patient)
    db.session.commit()

    return jsonify(patient.to_dict()), 201


@patients_bp.route('', methods=['GET'])
@token_required
def get_patients(user_token=None):
    patients = Patient.query.filter_by(is_deleted=False).all()
    return jsonify({
        'patients': [patient.to_dict() for patient in patients],
        'count': len(patients)
    }), 200


@patients_bp.route('/<int:patient_id>', methods=['GET'])
@token_required
def get_patient(patient_id, user_token=None):
    patient = Patient.query.filter_by(
        id=patient_id,
        is_deleted=False
    ).first()

    if not patient:
        return jsonify({'error': 'Patient not found'}), 404

    return jsonify(patient.to_dict()), 200


@patients_bp.route('/<int:patient_id>', methods=['PUT'])
@token_required
def update_patient(patient_id, user_token=None):
    patient = Patient.query.filter_by(
        id=patient_id,
        is_deleted=False
    ).first()

    if not patient:
        return jsonify({'error': 'Patient not found'}), 404

    data = request.get_json()
    if not data:
        return jsonify({'error': 'Request body is required'}), 400

    user = patient.user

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

    db.session.commit()
    return jsonify(patient.to_dict()), 200


@patients_bp.route('/<int:patient_id>', methods=['DELETE'])
@token_required
def soft_delete_patient(patient_id, user_token=None):
    patient = Patient.query.filter_by(
        id=patient_id,
        is_deleted=False
    ).first()

    if not patient:
        return jsonify({'error': 'Patient not found'}), 404

    patient.is_deleted = True
    db.session.commit()

    return jsonify({'message': 'Patient deleted successfully'}), 200
