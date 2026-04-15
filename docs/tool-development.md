# Tool Development Guide

## Overview

Tools are the interface between the Omnix Agent and external services. Each tool represents an action the agent can take in the real world.

## Tool Structure

All tools inherit from `BaseTool` and implement the `execute()` method:

```python
from app.tools import BaseTool

class MyTool(BaseTool):
    def __init__(self):
        super().__init__(
            name="my_tool_name",
            description="What this tool does"
        )
    
    async def execute(self, **kwargs):
        """Execute the tool"""
        try:
            # Your implementation
            return {"success": True, "data": result}
        except Exception as e:
            return {"success": False, "error": str(e)}
```

## Built-in Tools

### 1. Search Tool
Search for services by type and location

```python
tool.execute(
    service_type="plumber",
    location="New York, NY",
    radius=5000  # meters
)
```

### 2. Call Tool
Make phone calls using Twilio

```python
tool.execute(
    phone_number="+1-555-0123",
    message="Is your service available?"
)
```

### 3. Message Tool
Send SMS or email

```python
tool.execute(
    recipient="user@example.com",
    message="Your appointment is confirmed",
    message_type="email"  # or "sms"
)
```

### 4. Booking Tool
Book appointments or reservations

```python
tool.execute(
    service_name="John's Plumbing",
    phone="+1-555-0123",
    date="2024-01-15",
    time="14:00"
)
```

### 5. Location Tool
Get user location and nearby services

```python
tool.execute(
    user_id=1,
    service_type="restaurant"
)
```

### 6. Payment Tool
Process payments

```python
tool.execute(
    amount=50.00,
    currency="USD",
    payment_method="card"
)
```

### 7. Order Food Tool
Place food orders

```python
tool.execute(
    restaurant="Pizza Palace",
    items=["Margherita Pizza", "Coca Cola"],
    delivery_address="123 Main St, NYC"
)
```

### 8. Web Search Tool
Search the internet

```python
tool.execute(
    query="best plumbers near me",
    max_results=5
)
```

## Creating Custom Tools

### Step 1: Define the Tool Class

```python
from app.tools import BaseTool

class WeatherTool(BaseTool):
    def __init__(self):
        super().__init__(
            name="get_weather",
            description="Get weather forecast for a location"
        )
    
    async def execute(self, location: str, days: int = 1):
        try:
            # Call weather API
            result = await self.fetch_weather(location, days)
            return {"success": True, "data": result}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    async def fetch_weather(self, location, days):
        # Implementation here
        pass
```

### Step 2: Register the Tool

In `app/tools/__init__.py`:

```python
from .weather import WeatherTool

# Add to AVAILABLE_TOOLS
AVAILABLE_TOOLS = {
    "search_services": SearchTool(),
    "get_weather": WeatherTool(),  # New tool
    # ... other tools
}
```

### Step 3: Use in Agent

The agent will automatically discover and use your tool:

```
User: "What's the weather today in New York?"
↓
Agent: Recognizes weather inquiry
↓
Agent: Selects "get_weather" tool
↓
Tool: execute(location="New York", days=1)
↓
User receives: Weather forecast
```

## Tool Best Practices

### 1. Error Handling
Always handle errors gracefully:

```python
async def execute(self, **kwargs):
    try:
        result = await self.do_something(**kwargs)
        return {"success": True, "data": result}
    except ValueError as e:
        return {"success": False, "error": f"Invalid input: {e}"}
    except Exception as e:
        logger.error(f"Tool error: {e}")
        return {"success": False, "error": "Service unavailable"}
```

### 2. Validation
Validate inputs before execution:

```python
async def execute(self, amount: float, **kwargs):
    if amount <= 0:
        return {"success": False, "error": "Amount must be positive"}
    if amount > 999999:
        return {"success": False, "error": "Amount too large"}
    # ... proceed
```

### 3. Logging
Log important operations:

```python
logger.info(f"Processing {self.name} with params: {kwargs}")
# ... operation ...
logger.info(f"Successfully completed {self.name}")
```

### 4. Timeouts
Set appropriate timeouts for external calls:

```python
async def execute(self, url: str):
    try:
        response = await asyncio.wait_for(
            httpx.get(url),
            timeout=10.0
        )
    except asyncio.TimeoutError:
        return {"success": False, "error": "Request timeout"}
```

### 5. Rate Limiting
Implement rate limiting for API calls:

```python
from functools import wraps
import time

def rate_limit(calls_per_minute: int):
    def decorator(func):
        last_called = [0.0]
        min_interval = 60.0 / calls_per_minute
        
        @wraps(func)
        async def wrapper(*args, **kwargs):
            elapsed = time.time() - last_called[0]
            if elapsed < min_interval:
                await asyncio.sleep(min_interval - elapsed)
            result = await func(*args, **kwargs)
            last_called[0] = time.time()
            return result
        return wrapper
    return decorator
```

## Tool Response Format

All tools should return a consistent response format:

```python
{
    "success": True/False,
    "data": {...},           # Tool-specific data
    "error": "error message" # Only if success=False
}
```

### Success Response Example
```python
{
    "success": True,
    "data": {
        "plumber_id": "PL123",
        "name": "John's Plumbing",
        "rating": 4.8,
        "phone": "+1-555-0123",
        "available": True
    }
}
```

### Error Response Example
```python
{
    "success": False,
    "error": "No plumbers found in this area"
}
```

## Integration Examples

### With Google Maps API
```python
import googlemaps

class GoogleMapsTool(BaseTool):
    def __init__(self, api_key: str):
        super().__init__(name="google_maps", description="...")
        self.gmaps = googlemaps.Client(key=api_key)
    
    async def execute(self, query: str, location: str):
        try:
            places = self.gmaps.places(query, location=location)
            return {"success": True, "data": places["results"]}
        except Exception as e:
            return {"success": False, "error": str(e)}
```

### With Twilio
```python
from twilio.rest import Client

class TwilioTool(BaseTool):
    def __init__(self, account_sid: str, auth_token: str):
        super().__init__(name="twilio", description="...")
        self.client = Client(account_sid, auth_token)
    
    async def execute(self, to: str, message: str):
        try:
            msg = self.client.messages.create(
                body=message,
                from_=self.twilio_number,
                to=to
            )
            return {"success": True, "data": {"sid": msg.sid}}
        except Exception as e:
            return {"success": False, "error": str(e)}
```

## Testing Tools

```python
import pytest

@pytest.mark.asyncio
async def test_search_tool():
    tool = SearchTool()
    result = await tool.execute(
        service_type="plumber",
        location="New York, NY"
    )
    assert result["success"] == True
    assert "data" in result
```

## Monitoring Tool Usage

Tools are logged in the audit system:

```python
# Automatically tracked
- Tool name
- Parameters
- Success/failure
- Response time
- Any errors
- User ID
- Timestamp
```

View usage: `GET /api/v1/audit/tools`

## Tool Versioning

Support multiple versions:

```python
class SearchToolV2(BaseTool):
    def __init__(self):
        super().__init__(
            name="search_services_v2",
            description="Enhanced search with filters"
        )
```

## Rate Limiting & Quotas

Monitor API quotas:

```python
# In config
GOOGLE_MAPS_QUOTA_PER_DAY = 25000
TWILIO_QUOTA_PER_MONTH = 1000
```

Tools automatically track and respect quotas.

---

**Next Steps:**
- Study existing tool implementations
- Build a custom tool
- Test thoroughly
- Deploy and monitor
