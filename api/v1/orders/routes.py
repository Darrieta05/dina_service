"""Order management routes"""
from flask import Blueprint, request, jsonify
from core.models import db, Patient, Order
from core.auth import token_required

orders_bp = Blueprint('orders', __name__, url_prefix='/api/orders')


@orders_bp.route('', methods=['GET'])
@token_required
def get_orders(user_token=None):
    """Get all orders"""
    orders = Order.query.all()
    return jsonify({
        "orders": [o.to_dict() for o in orders],
        "count": len(orders)
    })


@orders_bp.route('', methods=['POST'])
@token_required
def create_order(user_token=None):
    """Create a new order"""
    data = request.get_json()
    
    if not data or not data.get('patient_id') or not data.get('description') or data.get('amount') is None:
        return jsonify({"error": "patient_id, description, and amount are required"}), 400
    
    if not Patient.query.get(data['patient_id']):
        return jsonify({"error": "Patient not found"}), 404
    
    order = Order(
        patient_id=data['patient_id'],
        description=data['description'],
        amount=data['amount'],
        status=data.get('status', 'pending')
    )
    
    db.session.add(order)
    db.session.commit()
    
    return jsonify(order.to_dict()), 201


@orders_bp.route('/<int:order_id>', methods=['GET'])
@token_required
def get_order(order_id, user_token=None):
    """Get a specific order by ID"""
    order = Order.query.get(order_id)
    if order:
        return jsonify(order.to_dict())
    return jsonify({"error": "Order not found"}), 404


@orders_bp.route('/<int:order_id>', methods=['PUT'])
@token_required
def update_order(order_id, user_token=None):
    """Update an order"""
    order = Order.query.get(order_id)
    if not order:
        return jsonify({"error": "Order not found"}), 404
    
    data = request.get_json()
    if data.get('description'):
        order.description = data['description']
    if data.get('amount') is not None:
        order.amount = data['amount']
    if data.get('status'):
        order.status = data['status']
    
    db.session.commit()
    return jsonify(order.to_dict())


@orders_bp.route('/<int:order_id>', methods=['DELETE'])
@token_required
def delete_order(order_id, user_token=None):
    """Delete an order"""
    order = Order.query.get(order_id)
    if not order:
        return jsonify({"error": "Order not found"}), 404

    db.session.delete(order)
    db.session.commit()
    return jsonify({"message": "Order deleted successfully"}), 200
