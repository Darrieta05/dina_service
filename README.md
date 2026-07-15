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

The service implements **OAuth 2.0 client credentials grant** and supports JWT Bearer token authentication.

### OAuth 2.0 Client Credentials Flow (Recommended)

This is the recommended approach for service-to-service authentication.

#### Step 1: Register an OAuth Client

First, authenticate with an existing token or use legacy user_id method to get initial access:

```bash
# Get initial token (legacy method with user_id)
INITIAL_TOKEN=$(curl -s -X POST http://localhost:5000/api/auth/token \
  -H "Content-Type: application/json" \
  -d '{"user_id": 1}' | python -m json.tool | grep token | head -1 | cut -d'"' -f4)
```

Then create an OAuth client:

```bash
curl -X POST http://localhost:5000/api/oauth/clients \
  -H "Authorization: Bearer $INITIAL_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"client_name": "My App", "description": "My first OAuth client"}'
```

Response:
```json
{
  "id": 1,
  "client_id": "client_X1Y2Z3...",
  "client_secret": "secret_A1B2C3...",
  "client_name": "My App",
  "description": "My first OAuth client",
  "is_active": true,
  "created_at": "2026-07-14T10:30:00",
  "user_id": 1,
  "note": "Store the client_secret securely. It will not be shown again."
}
```

**⚠️ Important:** Save the `client_secret` securely. It will never be shown again!

#### Step 2: Generate Access Token

Use your client credentials to get an access token:

**Form-urlencoded (OAuth 2.0 Standard):**
```bash
curl -X POST http://localhost:5000/api/auth/token \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "grant_type=client_credentials&client_id=client_X1Y2Z3...&client_secret=secret_A1B2C3..."
```

**Or JSON:**
```bash
curl -X POST http://localhost:5000/api/auth/token \
  -H "Content-Type: application/json" \
  -d '{
    "grant_type": "client_credentials",
    "client_id": "client_X1Y2Z3...",
    "client_secret": "secret_A1B2C3..."
  }'
```

Response:
```json
{
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
  "token_type": "Bearer",
  "expires_in": 86400,
  "client_id": "client_X1Y2Z3...",
  "user_id": 1
}
```

#### Step 3: Use Access Token

Use the `access_token` for all API requests:

```bash
curl -H "Authorization: Bearer <access_token>" \
  http://localhost:5000/api/users
```

### Legacy Authentication (Deprecated)

For quick testing, you can use the legacy user_id method:

```bash
curl -X POST http://localhost:5000/api/auth/token \
  -H "Content-Type: application/json" \
  -d '{"user_id": 1}'
```

## Security Best Practices

- **OAuth Client Secrets**: Store client secrets securely. They are hashed in the database and never shown after creation.
- **Token Expiration**: Tokens expire after 24 hours. Implement token refresh logic in your client applications.
- **HTTPS**: Always use HTTPS in production. Never transmit credentials over plain HTTP.
- **Secret Key**: Set `SECRET_KEY` environment variable to a strong, random value in production.
- **Rate Limiting**: Consider implementing rate limiting for the `/api/auth/token` endpoint in production.
- **Client Deactivation**: Use the `is_active` flag to temporarily disable OAuth clients without deleting them.

## API Endpoints

### Authentication (Public)
- `POST /api/auth/token` - Get Bearer token (OAuth 2.0 client credentials or legacy user_id)

### OAuth Client Management (Protected)
- `POST /api/oauth/clients` - Create a new OAuth client
- `GET /api/oauth/clients` - List all OAuth clients for authenticated user
- `GET /api/oauth/clients/<id>` - Get details of a specific OAuth client
- `PUT /api/oauth/clients/<id>` - Update an OAuth client
- `DELETE /api/oauth/clients/<id>` - Delete an OAuth client

### General (Public)
- `GET /` - Welcome message with service info
- `GET /api/health` - Health check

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
- `oauth_clients` - OAuth 2.0 client credentials (id, user_id, client_id, client_secret_hash, client_name, is_active, created_at)

### Initialize with Sample Data

```bash
python scripts/init_db.py
```

This will create the tables and populate them with sample users, orders, and appointments for testing.

### Example API Requests

**OAuth 2.0 Client Credentials Flow (Recommended):**

```bash
# 1. Get initial token using legacy user_id method
INITIAL_TOKEN=$(curl -s -X POST http://localhost:5000/api/auth/token \
  -H "Content-Type: application/json" \
  -d '{"user_id": 1}' | python -m json.tool | grep -m1 token | cut -d'"' -f4)

# 2. Create an OAuth client
OAUTH_RESPONSE=$(curl -s -X POST http://localhost:5000/api/oauth/clients \
  -H "Authorization: Bearer $INITIAL_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"client_name": "My App"}')

# Extract credentials from response
CLIENT_ID=$(echo $OAUTH_RESPONSE | python -c "import sys, json; print(json.load(sys.stdin)['client_id'])")
CLIENT_SECRET=$(echo $OAUTH_RESPONSE | python -c "import sys, json; print(json.load(sys.stdin)['client_secret'])")

# 3. Generate access token using client credentials
ACCESS_TOKEN=$(curl -s -X POST http://localhost:5000/api/auth/token \
  -H "Content-Type: application/json" \
  -d "{\"grant_type\": \"client_credentials\", \"client_id\": \"$CLIENT_ID\", \"client_secret\": \"$CLIENT_SECRET\"}" \
  | python -m json.tool | grep access_token | cut -d'"' -f4)

# 4. Use access token for API requests
curl -H "Authorization: Bearer $ACCESS_TOKEN" http://localhost:5000/api/users
```

**Quick Testing (Legacy):**

```bash
# Step 1: Get token
TOKEN=$(curl -s -X POST http://localhost:5000/api/auth/token \
  -H "Content-Type: application/json" \
  -d '{"user_id": 1}' | python -m json.tool | grep token | head -1 | cut -d'"' -f4)
```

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