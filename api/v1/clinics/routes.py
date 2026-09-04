"""Clinic management routes"""
from flask import Blueprint, request, jsonify

from core.models import db, Clinic
from core.auth import token_required


clinics_bp = Blueprint('clinics', __name__, url_prefix='/api/clinics')


@clinics_bp.route('', methods=['POST'])
@token_required
def create_clinic(user_token=None):
    data = request.get_json(silent=True)

    if not data:
        return jsonify({'error': 'Request body is required'}), 400

    required = ['name', 'address']
    missing = [field for field in required if not data.get(field)]
    if missing:
        return jsonify({
            'error': f"{', '.join(missing)} are required"
        }), 400

    clinic = Clinic(
        name=data['name'],
        phone=data.get('phone'),
        address=data['address']
    )

    db.session.add(clinic)
    db.session.commit()

    return jsonify(clinic.to_dict()), 201


@clinics_bp.route('', methods=['GET'])
@token_required
def get_clinics(user_token=None):
    clinics = Clinic.query.filter_by(is_deleted=False).all()

    return jsonify({
        'clinics': [clinic.to_dict() for clinic in clinics],
        'count': len(clinics)
    }), 200


@clinics_bp.route('/<int:clinic_id>', methods=['GET'])
@token_required
def get_clinic(clinic_id, user_token=None):
    clinic = Clinic.query.filter_by(
        id=clinic_id,
        is_deleted=False
    ).first()

    if not clinic:
        return jsonify({'error': 'Clinic not found'}), 404

    return jsonify(clinic.to_dict()), 200


@clinics_bp.route('/<int:clinic_id>', methods=['PUT'])
@token_required
def update_clinic(clinic_id, user_token=None):
    clinic = Clinic.query.filter_by(
        id=clinic_id,
        is_deleted=False
    ).first()

    if not clinic:
        return jsonify({'error': 'Clinic not found'}), 404

    data = request.get_json(silent=True)
    if not data:
        return jsonify({'error': 'Request body is required'}), 400

    if 'name' in data:
        clinic.name = data['name']

    if 'phone' in data:
        clinic.phone = data['phone']

    if 'address' in data:
        clinic.address = data['address']

    db.session.commit()

    return jsonify(clinic.to_dict()), 200


@clinics_bp.route('/<int:clinic_id>', methods=['DELETE'])
@token_required
def soft_delete_clinic(clinic_id, user_token=None):
    clinic = Clinic.query.filter_by(
        id=clinic_id,
        is_deleted=False
    ).first()

    if not clinic:
        return jsonify({'error': 'Clinic not found'}), 404

    clinic.is_deleted = True
    db.session.commit()

    return jsonify({'message': 'Clinic deleted successfully'}), 200
