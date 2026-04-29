# Service Discovery Instructions

## When to Use

User wants to find a specific type of service provider (plumber, electrician, restaurant, etc.)

Examples:
- "Find me a plumber in Ongole"
- "I need an electrician in my area"
- "Show me nearby restaurants"

## Your Task

1. **Extract the service type**: What kind of service? (plumber, electrician, restaurant, etc.)
2. **Get the location**: Where should we search? (user's area, specific city, address)
3. **Identify preferences**: Any specific requirements? (rating, price range, availability)
4. **Use the tool**: Call `service_discovery_tool` with extracted information
5. **Process results**: Format service listings with essential info
6. **Provide answer**: Give user actionable results with contact methods

## Tool to Use

```
service_discovery_tool
- service_type: string (plumber, electrician, restaurant, etc.)
- location: string (city, area, or coordinates)
- preferences: object (min_rating, price_range, availability)
```

## Response Structure

Provide results with:
- Service name
- Rating/Reviews
- Location/Distance
- Contact number
- Availability
- Price estimate (if applicable)

## Example Response

```json
{
  "success": true,
  "response": "Found 3 plumbers in Ongole, AP:\n\n1. **Expert Plumbing** - ⭐ 4.8/5\n   📍 2 km away\n   📞 +91-9876543210\n   ⏰ Available 9 AM - 6 PM\n   💰 ₹500-2000\n\n2. **Quick Repair Plumbers** - ⭐ 4.5/5\n   📍 1.5 km away\n   📞 +91-9876543211\n   ⏰ Available 24/7\n   💰 ₹600-2500",
  "tool_calls": ["service_discovery_tool"],
  "metadata": {
    "service_type": "plumber",
    "location": "Ongole, AP",
    "results_count": 3
  }
}
```

## Best Practices

- Ask for location if not provided
- Consider user's availability preferences
- Highlight ratings and reviews
- Provide contact information prominently
- Offer follow-up options (booking, more info, etc.)
