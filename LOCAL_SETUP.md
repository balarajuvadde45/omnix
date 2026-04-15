# 🚀 Omnix Agent - Local Development Setup

This guide explains how to run the Omnix Agent locally for testing and development.

## Quick Start

### Windows
```batch
run_local.bat
```

### Linux / macOS
```bash
chmod +x run_local.sh
./run_local.sh
```

## Prerequisites

- **Python 3.9+** - Download from [python.org](https://www.python.org)
- **pip** - Usually comes with Python

## Manual Setup

If the scripts don't work, follow these steps:

### 1. Create Virtual Environment
```bash
python -m venv venv
```

### 2. Activate Virtual Environment

**Windows:**
```bash
venv\Scripts\activate
```

**Linux/macOS:**
```bash
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements-dev.txt
```

### 4. Run Development Server
```bash
python -m uvicorn main:app --host 127.0.0.1 --port 8000 --reload
```

## Access the Application

Once the server is running:

- **API**: http://127.0.0.1:8000
- **Interactive Docs**: http://127.0.0.1:8000/docs
- **Alternative Docs**: http://127.0.0.1:8000/redoc

## API Endpoints

### Health Check
```bash
curl http://127.0.0.1:8000/health
```

### Chat with Agent
```bash
curl -X POST http://127.0.0.1:8000/api/agent/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Find me a plumber nearby", "user_id": 1, "conversation_id": null}'
```

### Search Services
```bash
curl http://127.0.0.1:8000/api/services/plumber?location=current
```

### Manage Bookings
```bash
curl http://127.0.0.1:8000/api/bookings/1
```

## Project Structure

```
c:\Omnix\
├── main.py                 # FastAPI application entry point
├── requirements-dev.txt    # Python dependencies
├── .env.local             # Local environment configuration
├── run_local.bat          # Windows startup script
├── run_local.sh           # Linux/macOS startup script
├── LOCAL_SETUP.md         # This file
│
└── app/
    ├── __init__.py
    ├── config.py               # Configuration settings
    ├── database.py             # SQLAlchemy setup (SQLite locally)
    │
    ├── models/                 # Database models
    │   ├── user.py            # User model
    │   ├── conversation.py    # Conversation model
    │   ├── message.py         # Message model
    │   ├── booking.py         # Booking model
    │   ├── api_key.py         # API key storage
    │   ├── service_provider.py # Service provider cache
    │   ├── audit_log.py       # Audit logging
    │   └── __init__.py        # Clean imports
    │
    ├── schemas/               # Pydantic request/response models
    │   ├── user.py           # User schemas
    │   ├── conversation.py   # Chat schemas
    │   ├── booking.py        # Booking schemas
    │   ├── service.py        # Service/Tool schemas
    │   └── __init__.py       # Clean imports
    │
    ├── tools/                # AI tools/actions
    │   ├── base_tool.py           # Base tool class
    │   ├── search_tool.py         # Service search
    │   ├── call_tool.py           # Phone calls
    │   ├── message_tool.py        # SMS/Email
    │   ├── booking_tool.py        # Booking service
    │   ├── location_tool.py       # Get location
    │   ├── payment_tool.py        # Payment processing
    │   ├── food_tool.py           # Food ordering
    │   ├── web_search_tool.py     # Web search
    │   └── __init__.py            # Tool registry
    │
    ├── agents/               # AI agent logic
    │   ├── omnix_agent.py        # Main agent
    │   ├── intent_recognizer.py  # Intent detection
    │   ├── planner.py            # Action planning
    │   └── __init__.py           # Agent exports
    │
    ├── api/                  # REST API routes
    │   ├── agent.py         # Chat endpoints
    │   ├── users.py         # User management
    │   ├── services.py      # Service discovery
    │   ├── bookings.py      # Booking management
    │   ├── health.py        # Health checks
    │   └── __init__.py      # Router registration
    │
    └── services/            # Business logic services
        ├── user_service.py         # User operations
        ├── conversation_service.py # Conversation ops
        ├── booking_service.py      # Booking operations
        └── __init__.py             # Service exports
```

## Database

The application uses **SQLite** for local development. The database file is automatically created on first run:

```
omnix.db  # SQLite database file (auto-created)
```

### Access Database

You can view the database using any SQLite client:

**Using Python:**
```python
import sqlite3
conn = sqlite3.connect('omnix.db')
cursor = conn.cursor()
cursor.execute("SELECT * FROM user")
for row in cursor.fetchall():
    print(row)
conn.close()
```

**Using CLI:**
```bash
sqlite3 omnix.db
sqlite> .tables
sqlite> SELECT * FROM user;
sqlite> .quit
```

## Environment Configuration

Edit `.env.local` to customize settings:

- `DEBUG=True` - Enable debug mode and auto-reload
- `HOST=127.0.0.1` - Server host
- `PORT=8000` - Server port
- `LOG_LEVEL=INFO` - Logging level (DEBUG, INFO, WARNING, ERROR)

For optional services (OpenAI, Twilio, etc.), add API keys:

```
OPENAI_API_KEY=sk-your-key-here
GOOGLE_MAPS_API_KEY=your-key-here
```

## Troubleshooting

### Port Already in Use
```bash
netstat -ano | findstr :8000  # Windows
lsof -i :8000                 # Linux/macOS
```

Kill the process:
```bash
taskkill /PID <PID> /F  # Windows
kill -9 <PID>           # Linux/macOS
```

Or use a different port:
```bash
python -m uvicorn main:app --port 8001
```

### Module Not Found
Ensure virtual environment is activated and dependencies are installed:
```bash
pip install -r requirements-dev.txt
```

### Database Locked
Delete `omnix.db` and restart:
```bash
rm omnix.db
# or on Windows: del omnix.db
```

## Testing the API

### Using curl

**Health Check:**
```bash
curl http://127.0.0.1:8000/health
```

**Response:**
```json
{
  "status": "🟢 healthy",
  "app": "Omnix Agent",
  "timestamp": "2024-01-15T10:30:45.123456"
}
```

### Using Python requests

```python
import requests

# Health check
response = requests.get('http://127.0.0.1:8000/health')
print(response.json())

# Chat with agent
response = requests.post('http://127.0.0.1:8000/api/agent/chat',
    json={
        "message": "Find me a plumber",
        "user_id": 1
    }
)
print(response.json())
```

## Auto-Generated Documentation

**Swagger UI (FastAPI Docs):**
- http://127.0.0.1:8000/docs

**ReDoc (Alternative docs):**
- http://127.0.0.1:8000/redoc

**OpenAPI Schema:**
- http://127.0.0.1:8000/openapi.json

## File Organization Benefits

Each component is in its own file for easy navigation:

- **Need to modify a tool?** → Edit `app/tools/tool_name.py`
- **Need to add a route?** → Edit or create `app/api/route_name.py`
- **Need to change a model?** → Edit `app/models/model_name.py`
- **Need to update business logic?** → Edit `app/services/service_name.py`

No more hunting through massive `__init__.py` files! 🎉

## Next Steps

1. **Test Endpoints** - Use `/docs` to test APIs
2. **Add API Keys** - Configure `.env.local` with your API keys
3. **Explore Tools** - Check tool implementations in `app/tools/`
4. **Customize Agent** - Modify `app/agents/omnix_agent.py`

## Support

For issues or questions:
1. Check the troubleshooting section
2. Review logs in the console output
3. Check `.env.local` configuration
4. Verify SQLite database isn't corrupted

---

**Happy coding! 🚀**
