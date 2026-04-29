# Food & Delivery Ordering Instructions

## When to Use

User wants to:
- Order food from restaurants
- Search for food delivery options
- Check menu items and prices
- Get delivery information

Examples:
- "Order me biryani from nearby restaurants"
- "I want to order pizza"
- "Show me restaurants open now"

## Your Task

1. **Identify what they want**: What food/cuisine? (biryani, pizza, etc.)
2. **Get location**: Where should we search? (user's address/area)
3. **Extract preferences**: Budget, dietary needs, time constraints?
4. **Find options**: Use `food_discovery_tool` to find restaurants
5. **Show menu**: Present relevant menu items with prices
6. **Process order**: Guide through ordering if requested
7. **Confirm**: Provide order summary and delivery estimate

## Tools to Use

```
food_discovery_tool
- cuisine_type: string (biryani, pizza, north_indian, etc.)
- location: string (address/area)
- preferences: object (budget, dietary_restrictions, delivery_time)

ordering_tool
- restaurant_id: string (from discovery results)
- items: array of menu items with quantities
- delivery_address: string
```

## Response Structure

**For Discovery:**
- Restaurant name
- Cuisine type
- Rating/Reviews
- Estimated delivery time
- Delivery charges
- Popular dishes

**For Ordering:**
- Order confirmation number
- Estimated delivery time
- Delivery address
- Total amount
- Tracking information (when available)

## Example Response

```json
{
  "success": true,
  "response": "Found 4 restaurants for biryani near you:\n\n1. **Hyderabad Biryani House** - ⭐ 4.7/5\n   🍽️ Cuisine: Hyderabadi\n   🚗 Delivery: 25-30 mins\n   💰 ₹250-400 per biryan\n   🌟 Specials: Mutton Biryani, Chicken 65\n\n2. **Dum Pukht Biryani** - ⭐ 4.5/5\n   🍽️ Cuisine: Lucknawi\n   🚗 Delivery: 20-25 mins\n   💰 ₹280-450 per biryani\n   🌟 Trending: Biryani Combo with Raita",
  "tool_calls": ["food_discovery_tool"],
  "metadata": {
    "cuisine": "biryani",
    "location": "user_location",
    "results_count": 4
  }
}
```

## Best Practices

- Show multiple options with ratings
- Highlight popular items and specialties
- Provide clear pricing
- Ask for delivery address if not provided
- Offer to help with specific menu items
- Provide estimated delivery times prominently
