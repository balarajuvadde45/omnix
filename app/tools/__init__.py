"""
Tools package - Import all tools here
"""

from typing import List, Optional, Dict
from app.tools.base_tool import BaseTool
from app.tools.search_tool import SearchTool
from app.tools.call_tool import CallTool
from app.tools.message_tool import SendMessageTool
from app.tools.booking_tool import BookingTool
from app.tools.location_tool import LocationTool
from app.tools.payment_tool import PaymentTool
from app.tools.food_tool import OrderFoodTool
from app.tools.web_search_tool import WebSearchTool

# Initialize all tools
AVAILABLE_TOOLS = {
    "search_services": SearchTool(),
    "make_call": CallTool(),
    "send_message": SendMessageTool(),
    "book_service": BookingTool(),
    "get_location": LocationTool(),
    "process_payment": PaymentTool(),
    "order_food": OrderFoodTool(),
    "web_search": WebSearchTool(),
}


def get_tool(tool_name: str) -> Optional[BaseTool]:
    """Get a tool by name"""
    return AVAILABLE_TOOLS.get(tool_name)


def list_tools() -> List[Dict[str, str]]:
    """List all available tools"""
    return [
        {
            "name": tool.name,
            "description": tool.description
        }
        for tool in AVAILABLE_TOOLS.values()
    ]

__all__ = ["BaseTool", "AVAILABLE_TOOLS", "get_tool", "list_tools"]
