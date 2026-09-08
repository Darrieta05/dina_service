"""User management routes"""
from flask import Blueprint, request, jsonify
from core.models import db, User
from core.auth import token_required

users_bp = Blueprint('users', __name__, url_prefix='/api/users')


@users_bp.route('', methods=['GET'])
@token_required
def get_users(user_token=None):
    """Get all users"""
    users = User.query.all()
    return jsonify({
        "users": [u.to_dict() for u in users],
        "count": len(users)
    })


@users_bp.route('', methods=['POST'])
@token_required
def create_user(user_token=None):
    """Create a new user"""
    data = request.get_json()
    required = ['first_name', 'first_lastname', 'second_lastname', 'email']
    
    if not data or not all(field in data for field in required):
        return jsonify({"error": f"{', '.join(required)} are required"}), 400
    
    if User.query.filter_by(email=data['email']).first():
        return jsonify({"error": "Email already exists"}), 409
    
    user = User(
        first_name=data['first_name'],
        second_name=data.get('second_name'),
        first_lastname=data['first_lastname'],
        second_lastname=data['second_lastname'],
        email=data['email'],
        phone=data.get('phone')
    )
    
    db.session.add(user)
    db.session.commit()
    
    return jsonify(user.to_dict()), 201


@users_bp.route('/<int:user_id>', methods=['GET'])
@token_required
def get_user(user_id, user_token=None):
    """Get a specific user by ID"""
    user = User.query.get(user_id)
    if user:
        return jsonify(user.to_dict())
    return jsonify({"error": "User not found"}), 404


@users_bp.route('/<int:user_id>', methods=['PUT'])
@token_required
def update_user(user_id, user_token=None):
    """Update a user"""
    user = User.query.get(user_id)
    if not user:
        return jsonify({"error": "User not found"}), 404
    
    data = request.get_json()
    if data.get('first_name'):
        user.first_name = data['first_name']
    if 'second_name' in data:
        user.second_name = data['second_name']
    if data.get('first_lastname'):
        user.first_lastname = data['first_lastname']
    if data.get('second_lastname'):
        user.second_lastname = data['second_lastname']
    if data.get('email'):
        existing_user = User.query.filter_by(email=data['email']).first()
        if existing_user and existing_user.id != user.id:
            return jsonify({"error": "Email already exists"}), 409
        user.email = data['email']
    if 'phone' in data:
        user.phone = data['phone']
    
    db.session.commit()
    return jsonify(user.to_dict())


@users_bp.route('/<int:user_id>', methods=['DELETE'])
@token_required
def delete_user(user_id, user_token=None):
    """Delete a user"""
    user = User.query.get(user_id)
    if not user:
        return jsonify({"error": "User not found"}), 404
    
    db.session.delete(user)
    db.session.commit()
    
    return jsonify({"message": "User deleted successfully"}), 200
