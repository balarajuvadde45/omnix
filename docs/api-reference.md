# Omnix Agent - API Reference

## Base URL
```
http://localhost:8000
```

## Authentication
Currently supports API key in headers:
```
Authorization: Bearer <token>
```

## Rate Limiting
- Limit: 100 requests per minute per user
- Headers:
  - `X-RateLimit-Limit: 100`
  - `X-RateLimit-Remaining: 95`
  - `X-RateLimit-Reset: 1642598400`

## Response Format

### Success Response
```json
{
  "success": true,
  "data": {},
  "message": "Operation successful"
}
```

### Error Response
```json
{
  "success": false,
  "error": "Error description",
  "status_code": 400
}
```

---

## Endpoints

### ✅ Health & Status

#### Health Check
```
GET /health
```
**Response:**
```json
{
  "status": "healthy",
  "timestamp": "2024-01-15T10:30:00Z"
}
```

#### Agent Status
```
GET /api/v1/agent/status
```
**Response:**
```json
{
  "status": "healthy",
  "agent": "Omnix",
  "model": "gpt-4",
  "temperature": 0.7,
  "tools_available": 8
}
```

---

### 💬 Chat & Conversation

#### Send Message to Agent
```
POST /api/v1/agent/chat
```

**Request:**
```json
{
  "message": "Find me a plumber and book an appointment",
  "conversation_id": null,
  "context": {
    "location": "New York, NY",
    "preferences": {}
  }
}
```

**Response:**
```json
{
  "conversation_id": 1,
  "message_id": 5,
  "response": "I found 3 plumbers near you. Would you like me to book with John's Plumbing?",
  "tools_used": ["search_services", "google_maps"],
  "next_steps": [
    "Would you like me to confirm the booking?",
    "Need different options?"
  ],
  "data": {
    "plumbers": [
      {
        "name": "John's Plumbing",
        "rating": 4.8,
        "phone": "+1-555-0123"
      }
    ]
  }
}
```

**Status Codes:**
- `200` - Success
- `400` - Bad request
- `404` - Conversation not found
- `500` - Server error

---

#### Get Conversation History
```
GET /api/v1/agent/history/{conversation_id}
```

**Response:**
```json
{
  "id": 1,
  "user_id": 1,
  "title": "Find me a plumber",
  "created_at": "2024-01-15T10:00:00Z",
  "updated_at": "2024-01-15T10:30:00Z",
  "messages": [
    {
      "id": 1,
      "role": "user",
      "content": "Find me a plumber",
      "created_at": "2024-01-15T10:00:00Z"
    },
    {
      "id": 2,
      "role": "assistant",
      "content": "I found some plumbers...",
      "tools_used": ["search_services"],
      "created_at": "2024-01-15T10:00:05Z"
    }
  ]
}
```

---

### 🔧 Tools

#### List Available Tools
```
GET /api/v1/agent/tools
```

**Response:**
```json
{
  "tools": [
    {
      "name": "search_services",
      "description": "Search for services (plumbers, restaurants, taxis) nearby"
    },
    {
      "name": "make_call",
      "description": "Make a phone call using Twilio API"
    },
    {
      "name": "send_message",
      "description": "Send SMS or email message"
    },
    {
      "name": "book_service",
      "description": "Book an appointment or reservation for a service"
    },
    {
      "name": "get_location",
      "description": "Get user's current location and nearby services"
    },
    {
      "name": "process_payment",
      "description": "Process payment for services or orders"
    },
    {
      "name": "order_food",
      "description": "Order food from restaurants"
    },
    {
      "name": "web_search",
      "description": "Search the internet for information"
    }
  ]
}
```

---

### 👤 User Management

#### Register User
```
POST /api/v1/users/register
```

**Request:**
```json
{
  "email": "user@example.com",
  "username": "john_doe",
  "password": "secure_password",
  "full_name": "John Doe"
}
```

**Response:**
```json
{
  "id": 1,
  "email": "user@example.com",
  "username": "john_doe",
  "full_name": "John Doe",
  "created_at": "2024-01-15T10:00:00Z"
}
```

---

#### Get User Profile
```
GET /api/v1/users/profile
```

**Response:**
```json
{
  "id": 1,
  "email": "user@example.com",
  "username": "john_doe",
  "full_name": "John Doe",
  "phone": "+1-555-1234",
  "location": "New York, NY",
  "latitude": 40.7128,
  "longitude": -74.0060,
  "preferences": {
    "language": "en",
    "timezone": "EST",
    "notifications": true
  },
  "created_at": "2024-01-15T10:00:00Z"
}
```

---

#### Update User Preferences
```
POST /api/v1/users/preferences
```

**Request:**
```json
{
  "language": "en",
  "timezone": "PST",
  "notifications_enabled": true,
  "custom_data": {
    "favorite_restaurants": ["Italian", "Chinese"]
  }
}
```

**Response:**
```json
{
  "success": true,
  "message": "Preferences updated"
}
```

---

### 📅 Bookings

#### Create Booking
```
POST /api/v1/bookings
```

**Request:**
```json
{
  "service_type": "plumber",
  "service_provider": "John's Plumbing",
  "service_details": {
    "issue": "Leaky pipe",
    "date": "2024-01-20",
    "time": "14:00"
  }
}
```

**Response:**
```json
{
  "id": 1,
  "service_type": "plumber",
  "service_provider": "John's Plumbing",
  "status": "pending",
  "scheduled_at": "2024-01-20T14:00:00Z",
  "created_at": "2024-01-15T10:00:00Z"
}
```

---

#### Get Bookings
```
GET /api/v1/bookings
```

**Query Parameters:**
- `status`: pending, confirmed, completed, cancelled
- `service_type`: plumber, restaurant, etc.
- `limit`: 10
- `offset`: 0

**Response:**
```json
{
  "total": 5,
  "bookings": [
    {
      "id": 1,
      "service_type": "plumber",
      "status": "confirmed",
      "scheduled_at": "2024-01-20T14:00:00Z"
    }
  ]
}
```

---

#### Update Booking
```
PUT /api/v1/bookings/{booking_id}
```

**Request:**
```json
{
  "status": "confirmed",
  "notes": "Customer confirmed via phone"
}
```

**Response:**
```json
{
  "success": true,
  "booking": {
    "id": 1,
    "status": "confirmed",
    "updated_at": "2024-01-15T10:30:00Z"
  }
}
```

---

### 🔍 Search

#### Search Services
```
POST /api/v1/services/search
```

**Request:**
```json
{
  "service_type": "plumber",
  "location": "New York, NY",
  "radius": 5000,
  "filters": {
    "min_rating": 4.0,
    "available_today": true
  }
}
```

**Response:**
```json
{
  "count": 3,
  "services": [
    {
      "id": 1,
      "name": "John's Plumbing",
      "service_type": "plumber",
      "location": "Manhattan",
      "phone": "+1-555-0123",
      "rating": 4.8,
      "reviews": 145,
      "distance": "0.5 km"
    }
  ]
}
```

---

## Error Codes

| Code | Message | Description |
|------|---------|-------------|
| 400 | Bad Request | Invalid parameters |
| 401 | Unauthorized | Authentication failed |
| 403 | Forbidden | Permission denied |
| 404 | Not Found | Resource not found |
| 429 | Too Many Requests | Rate limit exceeded |
| 500 | Internal Server Error | Server error |
| 503 | Service Unavailable | Service temporarily down |

---

## Example Workflows

### Workflow 1: Find and Book Plumber

```bash
# 1. Send request to agent
curl -X POST http://localhost:8000/api/v1/agent/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Find me a plumber in Manhattan and book for tomorrow at 2pm"
  }'

# Response includes conversation_id

# 2. Agent will use tools:
# - search_services (find plumbers)
# - google_maps (get location)
# - book_service (book appointment)
# - send_message (send confirmation)

# 3. Get full conversation
curl http://localhost:8000/api/v1/agent/history/1
```

### Workflow 2: Order Food

```bash
# Send request
curl -X POST http://localhost:8000/api/v1/agent/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Order me a margherita pizza from the nearest Italian restaurant"
  }'

# Agent will:
# - search_services (find restaurants)
# - Ask user to confirm
# - order_food (place order)
# - process_payment (charge card)
# - send_message (send confirmation)
```

---

## Pagination

For list endpoints:

```
GET /api/v1/resource?limit=10&offset=0
```

**Response:**
```json
{
  "total": 100,
  "limit": 10,
  "offset": 0,
  "data": [...]
}
```

---

## Filtering

Supported filters depend on the endpoint:

```
GET /api/v1/bookings?status=pending&service_type=plumber
```

---

## Rate Limit Headers

Every response includes:

```
X-RateLimit-Limit: 100
X-RateLimit-Remaining: 95
X-RateLimit-Reset: 1642598400
```

When limit is exceeded, you'll get:
```
HTTP 429 Too Many Requests
Retry-After: 60
```

---

## WebSocket (Real-time Chat)

For real-time conversations:

```
ws://localhost:8000/ws/chat/{conversation_id}?token=<jwt_token>
```

**Send message:**
```json
{
  "type": "message",
  "content": "Find me a plumber"
}
```

**Receive response:**
```json
{
  "type": "response",
  "content": "I found...",
  "tools_used": [...],
  "timestamp": "2024-01-15T10:00:00Z"
}
```

---

## API Documentation

Swagger UI: `http://localhost:8000/docs`
ReDoc: `http://localhost:8000/redoc`

---

## Support

For issues, questions, or feedback visit:
- GitHub Issues
- Email: support@omnix.dev
- Documentation: /docs
