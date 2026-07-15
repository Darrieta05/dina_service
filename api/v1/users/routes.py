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
    
    if not data or not data.get('name') or not data.get('email'):
        return jsonify({"error": "Name and email are required"}), 400
    
    if User.query.filter_by(email=data['email']).first():
        return jsonify({"error": "Email already exists"}), 409
    
    user = User(
        name=data['name'],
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
    if data.get('name'):
        user.name = data['name']
    if data.get('email'):
        user.email = data['email']
    if data.get('phone'):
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
