"""
Authentication and OAuth 2.0 routes
"""
from flask import Blueprint, request, jsonify
from core.models import db, User, OAuthClient
from core.auth import generate_token, generate_token_from_client, token_required

auth_bp = Blueprint('auth', __name__, url_prefix='/api/auth')
oauth_bp = Blueprint('oauth', __name__, url_prefix='/api/oauth')


@auth_bp.route('/token', methods=['POST'])
def get_token():
    """Generate a Bearer token using OAuth 2.0 or legacy user_id"""
    if request.is_json:
        data = request.get_json()
    else:
        data = request.form.to_dict()
    
    if not data:
        return jsonify({"error": "Request body is required"}), 400
    
    # OAuth 2.0 Client Credentials Flow
    if data.get('grant_type') == 'client_credentials':
        client_id = data.get('client_id')
        client_secret = data.get('client_secret')
        
        if not client_id or not client_secret:
            return jsonify({"error": "client_id and client_secret are required"}), 400
        
        oauth_client = OAuthClient.query.filter_by(client_id=client_id).first()
        if not oauth_client:
            return jsonify({"error": "Invalid client_id"}), 401
        if not oauth_client.is_active:
            return jsonify({"error": "Client is inactive"}), 401
        if not oauth_client.verify_secret(client_secret):
            return jsonify({"error": "Invalid client_secret"}), 401
        
        token = generate_token_from_client(client_id, oauth_client.user_id)
        return jsonify({
            "access_token": token,
            "token_type": "Bearer",
            "expires_in": 86400,
            "client_id": client_id,
            "user_id": oauth_client.user_id
        }), 200
    
    # Legacy flow: user_id
    elif data.get('user_id'):
        try:
            user_id = int(data.get('user_id'))
        except (ValueError, TypeError):
            return jsonify({"error": "user_id must be an integer"}), 400
        
        user = User.query.get(user_id)
        if not user:
            return jsonify({"error": "User not found"}), 404
        
        token = generate_token(user_id)
        return jsonify({
            "token": token,
            "type": "Bearer",
            "user_id": user_id,
            "user_name": user.full_name,
            "message": "Use this token in the Authorization header: 'Authorization: Bearer <token>'"
        }), 200
    
    else:
        return jsonify({"error": "grant_type parameter or user_id is required"}), 400


@oauth_bp.route('/clients', methods=['POST'])
@token_required
def create_oauth_client(user_token=None):
    """Create a new OAuth 2.0 client"""
    data = request.get_json()
    user_id = user_token.get('user_id')
    
    if not data or not data.get('client_name'):
        return jsonify({"error": "client_name is required"}), 400
    
    client_id, client_secret = OAuthClient.generate_client_credentials()
    oauth_client = OAuthClient(
        user_id=user_id,
        client_id=client_id,
        client_secret_hash=OAuthClient.hash_secret(client_secret),
        client_name=data['client_name'],
        description=data.get('description')
    )
    
    db.session.add(oauth_client)
    db.session.commit()
    
    return jsonify(oauth_client.to_dict_with_secret(client_secret)), 201


@oauth_bp.route('/clients', methods=['GET'])
@token_required
def list_oauth_clients(user_token=None):
    """List all OAuth clients for the authenticated user"""
    user_id = user_token.get('user_id')
    clients = OAuthClient.query.filter_by(user_id=user_id).all()
    
    return jsonify({
        "clients": [c.to_dict() for c in clients],
        "count": len(clients)
    }), 200


@oauth_bp.route('/clients/<int:client_id>', methods=['GET'])
@token_required
def get_oauth_client(client_id, user_token=None):
    """Get details of a specific OAuth client"""
    user_id = user_token.get('user_id')
    oauth_client = OAuthClient.query.get(client_id)
    
    if not oauth_client:
        return jsonify({"error": "Client not found"}), 404
    if oauth_client.user_id != user_id:
        return jsonify({"error": "Unauthorized"}), 403
    
    return jsonify(oauth_client.to_dict()), 200


@oauth_bp.route('/clients/<int:client_id>', methods=['PUT'])
@token_required
def update_oauth_client(client_id, user_token=None):
    """Update an OAuth client"""
    user_id = user_token.get('user_id')
    data = request.get_json()
    oauth_client = OAuthClient.query.get(client_id)
    
    if not oauth_client:
        return jsonify({"error": "Client not found"}), 404
    if oauth_client.user_id != user_id:
        return jsonify({"error": "Unauthorized"}), 403
    
    if data.get('client_name'):
        oauth_client.client_name = data['client_name']
    if data.get('description') is not None:
        oauth_client.description = data['description']
    if data.get('is_active') is not None:
        oauth_client.is_active = data['is_active']
    
    db.session.commit()
    return jsonify(oauth_client.to_dict()), 200


@oauth_bp.route('/clients/<int:client_id>', methods=['DELETE'])
@token_required
def delete_oauth_client(client_id, user_token=None):
    """Delete an OAuth client"""
    user_id = user_token.get('user_id')
    oauth_client = OAuthClient.query.get(client_id)
    
    if not oauth_client:
        return jsonify({"error": "Client not found"}), 404
    if oauth_client.user_id != user_id:
        return jsonify({"error": "Unauthorized"}), 403
    
    db.session.delete(oauth_client)
    db.session.commit()
    
    return jsonify({"message": "OAuth client deleted successfully"}), 200
