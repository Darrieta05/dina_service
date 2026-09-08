"""
Main Flask application factory
"""
from flask import Flask, jsonify
from config import config
from core import db


def create_app(config_name='development'):
    """Application factory"""
    app = Flask(__name__)
    
    # Load configuration
    app.config.from_object(config[config_name])
    
    # Initialize database
    db.init_app(app)
    
    with app.app_context():
        db.create_all()
    
    # Register blueprints
    from api.v1.auth.routes import auth_bp, oauth_bp
    from api.v1.users.routes import users_bp
    from api.v1.patients.routes import patients_bp
    from api.v1.doctors.routes import doctors_bp
    from api.v1.clinics.routes import clinics_bp
    from api.v1.orders.routes import orders_bp
    from api.v1.appointments.routes import appointments_bp
    from api.v1.tickets.routes import tickets_bp
    
    app.register_blueprint(auth_bp)
    app.register_blueprint(oauth_bp)
    app.register_blueprint(users_bp)
    app.register_blueprint(patients_bp)
    app.register_blueprint(doctors_bp)
    app.register_blueprint(clinics_bp)
    app.register_blueprint(orders_bp)
    app.register_blueprint(appointments_bp)
    app.register_blueprint(tickets_bp)
    
    # Health check endpoint
    @app.route('/api/health', methods=['GET'])
    def health():
        return jsonify({"status": "healthy", "message": "Dina Service is running"}), 200
    
    # Root endpoint
    @app.route('/', methods=['GET'])
    def index():
        return jsonify({
            "message": "Welcome to Dina Service",
            "version": "1.0.0",
            "documentation": "See README.md for API documentation",
            "health": "/api/health"
        }), 200
    
    return app


# Create app instance
app = create_app()

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
