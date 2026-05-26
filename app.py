from flask import Flask, jsonify, request
from datetime import datetime
from models import db, User, Order, Appointment, Ticket
from auth import token_required, generate_token
import os

app = Flask(__name__)

# Database configuration
basedir = os.path.abspath(os.path.dirname(__file__))
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(basedir, 'dina_service.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

# Create database tables
with app.app_context():
    db.create_all()


@app.route("/", methods=["GET"])
def home():
    """Welcome endpoint"""
    return jsonify({
        "message": "Welcome to the Dina Service API",
        "version": "1.0.0",
        "timestamp": datetime.now().isoformat(),
        "note": "This API requires Bearer token authentication. Use /api/auth/token to get a token."
    })


@app.route("/api/health", methods=["GET"])
def health_check():
    """Health check endpoint"""
    return jsonify({"status": "healthy", "service": "dina_service"})


# ===== AUTHENTICATION ENDPOINTS =====

@app.route("/api/auth/token", methods=["POST"])
def get_token():
    """
    Generate a Bearer token for a user.
    
    Request body:
    {
        "user_id": <int>
    }
    """
    data = request.get_json()
    
    if not data or not data.get('user_id'):
        return jsonify({"error": "user_id is required"}), 400
    
    # Verify user exists
    user = User.query.get(data['user_id'])
    if not user:
        return jsonify({"error": "User not found"}), 404
    
    # Generate token
    token = generate_token(data['user_id'])
    
    return jsonify({
        "token": token,
        "type": "Bearer",
        "user_id": data['user_id'],
        "user_name": user.name,
        "message": "Use this token in the Authorization header: 'Authorization: Bearer <token>'"
    }), 200


# ===== USER ENDPOINTS =====

@app.route("/api/users", methods=["GET"])
@token_required
def get_users(user_token=None):
    """Get all users"""
    users = User.query.all()
    return jsonify({
        "users": [u.to_dict() for u in users],
        "count": len(users)
    })


@app.route("/api/users", methods=["POST"])
@token_required
def create_user(user_token=None):
    """Create a new user"""
    data = request.get_json()
    
    if not data or not data.get('name') or not data.get('email'):
        return jsonify({"error": "Name and email are required"}), 400
    
    # Check if user already exists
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


@app.route("/api/users/<int:user_id>", methods=["GET"])
@token_required
def get_user(user_id, user_token=None):
    """Get a specific user by ID"""
    user = User.query.get(user_id)
    if user:
        return jsonify(user.to_dict())
    return jsonify({"error": "User not found"}), 404


@app.route("/api/users/<int:user_id>", methods=["PUT"])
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


@app.route("/api/users/<int:user_id>", methods=["DELETE"])
@token_required
def delete_user(user_id, user_token=None):
    """Delete a user"""
    user = User.query.get(user_id)
    if not user:
        return jsonify({"error": "User not found"}), 404
    
    db.session.delete(user)
    db.session.commit()
    
    return jsonify({"message": "User deleted successfully"}), 200


# ===== ORDER ENDPOINTS =====

@app.route("/api/orders", methods=["GET"])
@token_required
def get_orders(user_token=None):
    """Get all orders"""
    orders = Order.query.all()
    return jsonify({
        "orders": [o.to_dict() for o in orders],
        "count": len(orders)
    })


@app.route("/api/orders", methods=["POST"])
@token_required
def create_order(user_token=None):
    """Create a new order"""
    data = request.get_json()
    
    if not data or not data.get('user_id') or not data.get('description') or data.get('amount') is None:
        return jsonify({"error": "user_id, description, and amount are required"}), 400
    
    # Check if user exists
    if not User.query.get(data['user_id']):
        return jsonify({"error": "User not found"}), 404
    
    order = Order(
        user_id=data['user_id'],
        description=data['description'],
        amount=data['amount'],
        status=data.get('status', 'pending')
    )
    
    db.session.add(order)
    db.session.commit()
    
    return jsonify(order.to_dict()), 201


@app.route("/api/orders/<int:order_id>", methods=["GET"])
@token_required
def get_order(order_id, user_token=None):
    """Get a specific order by ID"""
    order = Order.query.get(order_id)
    if order:
        return jsonify(order.to_dict())
    return jsonify({"error": "Order not found"}), 404


@app.route("/api/orders/<int:order_id>", methods=["PUT"])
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


@app.route("/api/users/<int:user_id>/orders", methods=["GET"])
@token_required
def get_user_orders(user_id, user_token=None):
    """Get all orders for a specific user"""
    user = User.query.get(user_id)
    if not user:
        return jsonify({"error": "User not found"}), 404
    
    orders = Order.query.filter_by(user_id=user_id).all()
    return jsonify({
        "user_id": user_id,
        "orders": [o.to_dict() for o in orders],
        "count": len(orders)
    })


# ===== APPOINTMENT ENDPOINTS =====

@app.route("/api/appointments", methods=["GET"])
@token_required
def get_appointments(user_token=None):
    """Get all appointments"""
    appointments = Appointment.query.all()
    return jsonify({
        "appointments": [a.to_dict() for a in appointments],
        "count": len(appointments)
    })


@app.route("/api/appointments", methods=["POST"])
@token_required
def create_appointment(user_token=None):
    """Create a new appointment"""
    data = request.get_json()
    
    required = ['user_id', 'title', 'appointment_date']
    if not data or not all(field in data for field in required):
        return jsonify({"error": f"{', '.join(required)} are required"}), 400
    
    # Check if user exists
    if not User.query.get(data['user_id']):
        return jsonify({"error": "User not found"}), 404
    
    try:
        appointment_date = datetime.fromisoformat(data['appointment_date'])
    except ValueError:
        return jsonify({"error": "Invalid appointment_date format (use ISO format)"}), 400
    
    appointment = Appointment(
        user_id=data['user_id'],
        title=data['title'],
        description=data.get('description'),
        appointment_date=appointment_date,
        status=data.get('status', 'scheduled')
    )
    
    db.session.add(appointment)
    db.session.commit()
    
    return jsonify(appointment.to_dict()), 201


@app.route("/api/appointments/<int:appointment_id>", methods=["GET"])
@token_required
def get_appointment(appointment_id, user_token=None):
    """Get a specific appointment by ID"""
    appointment = Appointment.query.get(appointment_id)
    if appointment:
        return jsonify(appointment.to_dict())
    return jsonify({"error": "Appointment not found"}), 404


@app.route("/api/appointments/<int:appointment_id>", methods=["PUT"])
@token_required
def update_appointment(appointment_id, user_token=None):
    """Update an appointment"""
    appointment = Appointment.query.get(appointment_id)
    if not appointment:
        return jsonify({"error": "Appointment not found"}), 404
    
    data = request.get_json()
    if data.get('title'):
        appointment.title = data['title']
    if data.get('description'):
        appointment.description = data['description']
    if data.get('appointment_date'):
        try:
            appointment.appointment_date = datetime.fromisoformat(data['appointment_date'])
        except ValueError:
            return jsonify({"error": "Invalid appointment_date format"}), 400
    if data.get('status'):
        appointment.status = data['status']
    
    db.session.commit()
    return jsonify(appointment.to_dict())


@app.route("/api/users/<int:user_id>/appointments", methods=["GET"])
@token_required
def get_user_appointments(user_id, user_token=None):
    """Get all appointments for a specific user"""
    user = User.query.get(user_id)
    if not user:
        return jsonify({"error": "User not found"}), 404
    
    appointments = Appointment.query.filter_by(user_id=user_id).all()
    return jsonify({
        "user_id": user_id,
        "appointments": [a.to_dict() for a in appointments],
        "count": len(appointments)
    })


# ===== TICKET ENDPOINTS =====

@app.route("/api/tickets", methods=["GET"])
@token_required
def get_tickets(user_token=None):
    """Get all tickets"""
    tickets = Ticket.query.all()
    return jsonify({
        "tickets": [t.to_dict() for t in tickets],
        "count": len(tickets)
    })


@app.route("/api/tickets", methods=["POST"])
@token_required
def create_ticket(user_token=None):
    """Create a new ticket"""
    data = request.get_json()
    
    required = ['user_id', 'type']
    if not data or not all(field in data for field in required):
        return jsonify({"error": f"{', '.join(required)} are required"}), 400
    
    # Validate ticket type
    valid_types = ['monitor', 'test', 'clinical']
    if data['type'] not in valid_types:
        return jsonify({"error": f"type must be one of: {', '.join(valid_types)}"}), 400
    
    # Check if user exists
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


@app.route("/api/tickets/<int:ticket_id>", methods=["GET"])
@token_required
def get_ticket(ticket_id, user_token=None):
    """Get a specific ticket by ID"""
    ticket = Ticket.query.get(ticket_id)
    if ticket:
        return jsonify(ticket.to_dict())
    return jsonify({"error": "Ticket not found"}), 404


@app.route("/api/tickets/<int:ticket_id>", methods=["PUT"])
@token_required
def update_ticket(ticket_id, user_token=None):
    """Update a ticket"""
    ticket = Ticket.query.get(ticket_id)
    if not ticket:
        return jsonify({"error": "Ticket not found"}), 404
    
    data = request.get_json()
    
    # Validate status if provided
    if data.get('status'):
        valid_statuses = ['Open', 'Closed']
        if data['status'] not in valid_statuses:
            return jsonify({"error": f"status must be one of: {', '.join(valid_statuses)}"}), 400
        ticket.status = data['status']
    
    # Validate type if provided
    if data.get('type'):
        valid_types = ['monitor', 'test', 'clinical']
        if data['type'] not in valid_types:
            return jsonify({"error": f"type must be one of: {', '.join(valid_types)}"}), 400
        ticket.ticket_type = data['type']
    
    db.session.commit()
    return jsonify(ticket.to_dict())


@app.route("/api/tickets/<int:ticket_id>", methods=["DELETE"])
@token_required
def delete_ticket(ticket_id, user_token=None):
    """Delete a ticket"""
    ticket = Ticket.query.get(ticket_id)
    if not ticket:
        return jsonify({"error": "Ticket not found"}), 404
    
    db.session.delete(ticket)
    db.session.commit()
    
    return jsonify({"message": "Ticket deleted successfully"}), 200


@app.route("/api/users/<int:user_id>/tickets", methods=["GET"])
@token_required
def get_user_tickets(user_id, user_token=None):
    """Get all tickets for a specific user"""
    user = User.query.get(user_id)
    if not user:
        return jsonify({"error": "User not found"}), 404
    
    tickets = Ticket.query.filter_by(user_id=user_id).all()
    return jsonify({
        "user_id": user_id,
        "tickets": [t.to_dict() for t in tickets],
        "count": len(tickets)
    })


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
