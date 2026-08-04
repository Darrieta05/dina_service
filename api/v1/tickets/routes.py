"""Ticket management routes"""
from flask import Blueprint, request, jsonify
from core.models import db, Order, Ticket, TicketStatus
from core.auth import token_required

tickets_bp = Blueprint('tickets', __name__, url_prefix='/api/tickets')


@tickets_bp.route('/statuses', methods=['GET'])
def get_ticket_statuses():
    """Get all active ticket statuses"""
    statuses = TicketStatus.query.filter_by(is_archived=False).all()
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
    
    required = ['order_id', 'status_id', 'type']
    if not data or not all(field in data for field in required):
        return jsonify({"error": f"{', '.join(required)} are required"}), 400
    
    valid_types = ['monitor', 'test', 'clinical']
    if data['type'] not in valid_types:
        return jsonify({"error": f"type must be one of: {', '.join(valid_types)}"}), 400
    
    if not Order.query.get(data['order_id']):
        return jsonify({"error": "Order not found"}), 404
    if not TicketStatus.query.get(data['status_id']):
        return jsonify({"error": "Ticket status not found"}), 404
    
    ticket = Ticket(
        order_id=data['order_id'],
        status_id=data['status_id'],
        type=data['type']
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
    
    if data.get('order_id'):
        if not Order.query.get(data['order_id']):
            return jsonify({"error": "Order not found"}), 404
        ticket.order_id = data['order_id']

    if data.get('status_id'):
        if not TicketStatus.query.get(data['status_id']):
            return jsonify({"error": "Ticket status not found"}), 404
        ticket.status_id = data['status_id']
    
    if data.get('type'):
        valid_types = ['monitor', 'test', 'clinical']
        if data['type'] not in valid_types:
            return jsonify({"error": f"type must be one of: {', '.join(valid_types)}"}), 400
        ticket.type = data['type']
    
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
