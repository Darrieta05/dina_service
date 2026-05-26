# dina_service

A simple REST API service built with Flask that returns JSON data.

## Features

- Simple REST API endpoints
- JSON responses
- User data management
- Health check endpoint

## Setup

### Option 1: Local Python Installation

#### Install Dependencies

```bash
pip install -r requirements.txt
```

#### Run the Service

```bash
python app.py
```

### Option 2: Docker

#### Build and Run with Docker Compose

```bash
docker-compose up
```

#### Or Build and Run Manually

```bash
# Build the image
docker build -t dina_service .

# Run the container
docker run -p 5000:5000 dina_service
```

The service will start on `http://localhost:5000`

## Authentication

All data endpoints require Bearer token authentication. The service uses JWT (JSON Web Tokens) for security.

### Getting a Token

Before accessing any protected endpoint, you need to get a Bearer token:

```bash
curl -X POST http://localhost:5000/api/auth/token \
  -H "Content-Type: application/json" \
  -d '{"user_id": 1}'
```

Response:
```json
{
  "token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
  "type": "Bearer",
  "user_id": 1,
  "user_name": "Alice Johnson",
  "message": "Use this token in the Authorization header: 'Authorization: Bearer <token>'"
}
```

### Using the Token

Include the token in the `Authorization` header of all protected requests:

```bash
curl -H "Authorization: Bearer <your-token>" http://localhost:5000/api/users
```

### Security Notes

- Tokens expire after 24 hours by default
- In production, set the `SECRET_KEY` environment variable to a secure random string
- Never commit the actual secret key to version control
- Use HTTPS in production environments

## API Endpoints

### General (Public)
- `GET /` - Welcome message with service info
- `GET /api/health` - Health check
- `POST /api/auth/token` - Get Bearer token

### Users (Protected)
- `GET /api/users` - Get all users
- `POST /api/users` - Create a new user
- `GET /api/users/<id>` - Get a specific user by ID
- `PUT /api/users/<id>` - Update a user
- `DELETE /api/users/<id>` - Delete a user

### Orders (Protected)
- `GET /api/orders` - Get all orders
- `POST /api/orders` - Create a new order
- `GET /api/orders/<id>` - Get a specific order by ID
- `PUT /api/orders/<id>` - Update an order
- `GET /api/users/<id>/orders` - Get all orders for a user

### Appointments (Protected)
- `GET /api/appointments` - Get all appointments
- `POST /api/appointments` - Create a new appointment
- `GET /api/appointments/<id>` - Get a specific appointment by ID
- `PUT /api/appointments/<id>` - Update an appointment
- `GET /api/users/<id>/appointments` - Get all appointments for a user

### Tickets (Protected)
- `GET /api/tickets` - Get all tickets
- `POST /api/tickets` - Create a new ticket
- `GET /api/tickets/<id>` - Get a specific ticket by ID
- `PUT /api/tickets/<id>` - Update a ticket
- `DELETE /api/tickets/<id>` - Delete a ticket
- `GET /api/users/<id>/tickets` - Get all tickets for a user

## Database

The service uses **SQLite** for data persistence. The database file is automatically created at `dina_service.db` on first run.

**Tables:**
- `users` - User information (id, name, email, phone, created_at)
- `orders` - Order tracking (id, user_id, description, amount, status, created_at, updated_at)
- `appointments` - Appointment scheduling (id, user_id, title, description, appointment_date, status, created_at)
- `tickets` - Support tickets (id, user_id, type, status, created_at, updated_at)

### Initialize with Sample Data

```bash
python init_db.py
```

This will create the tables and populate them with sample users, orders, and appointments for testing.

### Example API Requests

**Step 1: Get a Bearer token**
```bash
TOKEN=$(curl -s -X POST http://localhost:5000/api/auth/token \
  -H "Content-Type: application/json" \
  -d '{"user_id": 1}' | grep -o '"token":"[^"]*' | cut -d'"' -f4)
```

**Step 2: Use the token in requests**

```bash
# Get all users
curl -H "Authorization: Bearer $TOKEN" \
  http://localhost:5000/api/users

# Create a user
curl -X POST http://localhost:5000/api/users \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"name": "John Doe", "email": "john@example.com", "phone": "555-1234"}'

# Create an order
curl -X POST http://localhost:5000/api/orders \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"user_id": 1, "description": "Project Work", "amount": 5000, "status": "pending"}'

# Get user orders
curl -H "Authorization: Bearer $TOKEN" \
  http://localhost:5000/api/users/1/orders

# Create an appointment
curl -X POST http://localhost:5000/api/appointments \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"user_id": 1, "title": "Meeting", "description": "Project discussion", "appointment_date": "2026-05-30T10:00:00"}'

# Get user appointments
curl -H "Authorization: Bearer $TOKEN" \
  http://localhost:5000/api/users/1/appointments

# Create a ticket (type: monitor, test, or clinical)
curl -X POST http://localhost:5000/api/tickets \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"user_id": 1, "type": "monitor", "status": "Open"}'

# Get all tickets
curl -H "Authorization: Bearer $TOKEN" \
  http://localhost:5000/api/tickets

# Update ticket status
curl -X PUT http://localhost:5000/api/tickets/1 \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"status": "Closed"}'

# Get user tickets
curl -H "Authorization: Bearer $TOKEN" \
  http://localhost:5000/api/users/1/tickets

# Delete a ticket
curl -X DELETE http://localhost:5000/api/tickets/1 \
  -H "Authorization: Bearer $TOKEN"
```