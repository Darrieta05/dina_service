"""Ticket management routes"""
from flask import Blueprint, request, jsonify
from core.models import db, User, Ticket, TicketState
from core.auth import token_required

tickets_bp = Blueprint('tickets', __name__, url_prefix='/api/tickets')


@tickets_bp.route('/statuses', methods=['GET'])
def get_ticket_statuses():
    """Get all active ticket statuses"""
    statuses = TicketState.query.filter_by(is_archived=False).all()
    return jsonify({
        "statuses": [s.to_dict() for s in statuses],
        "count": len(statuses)
    }), 200


@tickets_bp.route('', methods=['GET'])
@token_required
def get_tickets(user_token=None):
    """Get all tickets"""
    tickets = Ticket.query.all()
    return jsonify({
        "tickets": [t.to_dict() for t in tickets],
        "count": len(tickets)
    })


@tickets_bp.route('', methods=['POST'])
@token_required
def create_ticket(user_token=None):
    """Create a new ticket"""
    data = request.get_json()
    
    required = ['user_id', 'type']
    if not data or not all(field in data for field in required):
        return jsonify({"error": f"{', '.join(required)} are required"}), 400
    
    valid_types = ['monitor', 'test', 'clinical']
    if data['type'] not in valid_types:
        return jsonify({"error": f"type must be one of: {', '.join(valid_types)}"}), 400
    
    if not User.query.get(data['user_id']):
        return jsonify({"error": "User not found"}), 404
    
    ticket = Ticket(
        user_id=data['user_id'],
        ticket_type=data['type'],
        status=data.get('status', 'Open')
    )
    
    db.session.add(ticket)
    db.session.commit()
    
    return jsonify(ticket.to_dict()), 201


@tickets_bp.route('/<int:ticket_id>', methods=['GET'])
@token_required
def get_ticket(ticket_id, user_token=None):
    """Get a specific ticket by ID"""
    ticket = Ticket.query.get(ticket_id)
    if ticket:
        return jsonify(ticket.to_dict())
    return jsonify({"error": "Ticket not found"}), 404


@tickets_bp.route('/<int:ticket_id>', methods=['PUT'])
@token_required
def update_ticket(ticket_id, user_token=None):
    """Update a ticket"""
    ticket = Ticket.query.get(ticket_id)
    if not ticket:
        return jsonify({"error": "Ticket not found"}), 404
    
    data = request.get_json()
    
    if data.get('status'):
        valid_statuses = ['Open', 'Closed']
        if data['status'] not in valid_statuses:
            return jsonify({"error": f"status must be one of: {', '.join(valid_statuses)}"}), 400
        ticket.status = data['status']
    
    if data.get('type'):
        valid_types = ['monitor', 'test', 'clinical']
        if data['type'] not in valid_types:
            return jsonify({"error": f"type must be one of: {', '.join(valid_types)}"}), 400
        ticket.ticket_type = data['type']
    
    db.session.commit()
    return jsonify(ticket.to_dict())


@tickets_bp.route('/<int:ticket_id>', methods=['DELETE'])
@token_required
def delete_ticket(ticket_id, user_token=None):
    """Delete a ticket"""
    ticket = Ticket.query.get(ticket_id)
    if not ticket:
        return jsonify({"error": "Ticket not found"}), 404
    
    db.session.delete(ticket)
    db.session.commit()
    return jsonify({"message": "Ticket deleted successfully"}), 200
