"""
Omnix Agent - Quick Start Guide

This guide will help you get started with Omnix Agent in 5 minutes!
"""

# Quick Start Examples

## Example 1: Health Check

```bash
curl http://localhost:8000/health
```

Response:
```json
{
  "status": "healthy",
  "timestamp": "2024-01-15T10:00:00Z"
}
```

## Example 2: Send Message to Agent

```bash
curl -X POST http://localhost:8000/api/v1/agent/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Find me a plumber in New York and book an appointment for tomorrow at 2pm",
    "conversation_id": null,
    "context": {
      "location": "New York, NY"
    }
  }'
```

Response:
```json
{
  "conversation_id": 1,
  "message_id": 1,
  "response": "I found 3 plumbers near you. I'm contacting them to check availability. The top-rated option is John's Plumbing with 4.8 stars...",
  "tools_used": ["search_services", "google_maps", "make_call"],
  "next_steps": [
    "Would you like me to confirm the booking with John's Plumbing?",
    "Need different options?"
  ]
}
```

## Example 3: Get Conversation History

```bash
curl http://localhost:8000/api/v1/agent/history/1
```

## Example 4: List Available Tools

```bash
curl http://localhost:8000/api/v1/agent/tools
```

## Example 5: Order Food

```bash
curl -X POST http://localhost:8000/api/v1/agent/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Order me a margherita pizza from the nearest Italian restaurant",
    "context": {
      "location": "Manhattan"
    }
  }'
```

## Example 6: Check Agent Status

```bash
curl http://localhost:8000/api/v1/agent/status
```

Response:
```json
{
  "status": "healthy",
  "agent": "Omnix",
  "model": "gpt-4",
  "temperature": 0.7,
  "tools_available": 8
}
```

## Example 7: Using Python

```python
import requests

# Initialize
base_url = "http://localhost:8000"
headers = {"Content-Type": "application/json"}

# Send request
response = requests.post(
    f"{base_url}/api/v1/agent/chat",
    headers=headers,
    json={
        "message": "Find me a good coffee shop nearby",
        "context": {"location": "New York, NY"}
    }
)

# Get response
data = response.json()
print(f"Agent: {data['response']}")
print(f"Tools used: {data['tools_used']}")
print(f"Next steps: {data['next_steps']}")
```

## Common Use Cases

### 1. Service Search and Booking

User: "Find me a plumber and book for tomorrow at 2pm"

- Agent searches for plumbers
- Shows options to user
- Books appointment
- Sends confirmation SMS

### 2. Food Ordering

User: "Order me a vegetarian pizza"

- Agent finds restaurants
- Shows menu and options
- Takes user preferences
- Places order
- Confirms delivery

### 3. Information Search

User: "Find me the best rated Italian restaurants in my area"

- Agent searches for restaurants
- Shows options with ratings
- Provides contact info
- Offers to make reservation

### 4. Complex Task

User: "I need a taxi to airport in 30 minutes, book a table at Giovanni's for tonight at 7, and order groceries"

- Agent handles multiple tasks in parallel
- Coordinates all services
- Provides confirmations for each

## Conversation Flow

```
User Message
    ↓
Agent Processing
    ├─ Understand Intent
    ├─ Plan Steps
    ├─ Select Tools
    └─ Execute Actions
        ├─ Search Services
        ├─ Get Details
        ├─ Book/Order
        └─ Confirm
    ↓
Response to User
    ├─ Main Response
    ├─ Tools Used
    └─ Next Steps
```

## API Response Format

All successful API calls return:

```json
{
  "success": true,
  "data": {
    "key": "value"
  },
  "message": "Operation successful"
}
```

Error responses:

```json
{
  "success": false,
  "error": "Error description",
  "status_code": 400
}
```

## Troubleshooting Quick Fixes

| Problem | Solution |
|---------|----------|
| 503 Service Unavailable | API not running, check `docker-compose ps` |
| Connection refused | Redis not running, start `redis-server` |
| Database error | PostgreSQL not running, check connection |
| Slow responses | Redis cache not working, verify Redis health |
| Model not responding | Check OPENAI_API_KEY in .env |

## Development Workflow

1. **Start all services**: `docker-compose up -d`
2. **Check health**: `curl http://localhost:8000/health`
3. **Make requests**: Use curl, Postman, or Python requests
4. **Monitor logs**: `docker-compose logs -f api`
5. **Debug issues**: `docker-compose exec api python -c "..."`

## Advanced Features

### Multi-turn Conversation

```json
{
  "message": "Next, add a side salad",
  "conversation_id": 1
}
```

Agent remembers previous context!

### Context Passing

```json
{
  "message": "Book an appointment",
  "context": {
    "user_preferences": {"time": "afternoon"},
    "budget": 100,
    "distance": "5km"
  }
}
```

### Tool Selection

Agent automatically selects the best tools. You can also request specific actions:

```json
{
  "message": "Find plumbers ONLY (don't contact them yet)",
  "context": {
    "action": "search_only"
  }
}
```

## Rate Limiting

- 100 requests per minute per user
- Exceeding limit returns 429 status code

Check remaining quota in response headers:
```
X-RateLimit-Remaining: 95
X-RateLimit-Reset: 1642598400
```

## WebSocket for Real-time Chat (Beta)

Connect to real-time chat:

```javascript
const ws = new WebSocket('ws://localhost:8000/ws/chat/1?token=your_token');

ws.onmessage = (event) => {
  const response = JSON.parse(event.data);
  console.log('Agent:', response.content);
};

ws.send(JSON.stringify({
  type: 'message',
  content: 'Find me a coffee shop'
}));
```

## Next Steps

1. ✅ API is running
2. 📖 Read [API Reference](./docs/api-reference.md)
3. 🛠️ Learn [Tool Development](./docs/tool-development.md)
4. 🏗️ Study [Architecture](./docs/architecture.md)
5. 🚀 Deploy to production with [Deployment Guide](./docs/deployment.md)

## Documentation

- README: Main documentation
- Architecture: System design
- API Reference: All endpoints
- Tool Development: Creating new tools
- Deployment: Production setup
- Contributing: How to contribute

## Support

- 📧 Email: support@omnix.dev
- 💬 GitHub Discussions
- 🐛 Issues: Report bugs
- 📚 Docs: `/docs` folder

---

**You're all set! Start building with Omnix Agent! 🚀**
