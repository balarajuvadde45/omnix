"""
MCP Server Setup - Model Context Protocol for Real-time Tools
Enables dynamic tool discovery and execution
"""

import logging
from typing import List, Dict, Any, Optional
import json
from datetime import datetime

logger = logging.getLogger(__name__)


class MCPToolDefinition:
    """Define an MCP tool"""
    
    def __init__(
        self,
        name: str,
        description: str,
        input_schema: Dict[str, Any],
        tool_prompt: str,
    ):
        self.name = name
        self.description = description
        self.input_schema = input_schema
        self.tool_prompt = tool_prompt
        self.created_at = datetime.utcnow()
    
    def to_dict(self) -> Dict:
        return {
            "name": self.name,
            "description": self.description,
            "input_schema": self.input_schema,
            "tool_prompt": self.tool_prompt,
        }


class MCPToolRegistry:
    """Registry for all MCP tools"""
    
    def __init__(self):
        self.tools: Dict[str, MCPToolDefinition] = {}
        self._initialize_default_tools()
    
    def _initialize_default_tools(self):
        """Initialize default tools"""
        
        # Search Tool
        self.register_tool(MCPToolDefinition(
            name="search_services",
            description="Search for local services (restaurants, plumbers, etc.)",
            input_schema={
                "type": "object",
                "properties": {
                    "service_type": {"type": "string", "description": "Type of service"},
                    "location": {"type": "string", "description": "Location to search"},
                    "radius": {"type": "integer", "description": "Search radius in km"},
                },
                "required": ["service_type", "location"],
            },
            tool_prompt="""You are a service search specialist. When the user asks for services:
1. Identify the service type needed
2. Determine their location
3. Use the search_services tool to find options
4. Present results with ratings and reviews
5. Ask if they want to book or need more info""",
        ))
        
        # Booking Tool
        self.register_tool(MCPToolDefinition(
            name="book_service",
            description="Book an appointment or reservation",
            input_schema={
                "type": "object",
                "properties": {
                    "service_name": {"type": "string"},
                    "phone": {"type": "string", "description": "Service provider phone number"},
                    "date": {"type": "string", "description": "YYYY-MM-DD format"},
                    "time": {"type": "string", "description": "HH:MM 24-hour format"},
                    "duration_minutes": {"type": "integer"},
                },
                "required": ["service_name", "phone", "date", "time"],
            },
            tool_prompt="""You are a booking specialist. When booking:
1. Collect all necessary details
2. Confirm date and time with user
3. Execute the booking
4. Provide confirmation number
5. Offer to add reminders""",
        ))
        
        # Payment Tool
        self.register_tool(MCPToolDefinition(
            name="process_payment",
            description="Process payment for services or orders",
            input_schema={
                "type": "object",
                "properties": {
                    "amount": {"type": "number"},
                    "currency": {"type": "string", "default": "USD"},
                    "payment_method": {"type": "string"},
                    "description": {"type": "string"},
                },
                "required": ["amount"],
            },
            tool_prompt="""You are a payment processor. When handling payments:
1. Confirm amount and currency
2. Verify payment method
3. Process securely
4. Provide receipt
5. Handle disputes professionally""",
        ))
        
        # Communication Tool
        self.register_tool(MCPToolDefinition(
            name="make_call",
            description="Call a service provider or contact",
            input_schema={
                "type": "object",
                "properties": {
                    "phone_number": {"type": "string"},
                    "message": {"type": "string", "description": "What the assistant should say during the call"},
                    "callback_url": {"type": "string"},
                },
                "required": ["phone_number", "message"],
            },
            tool_prompt="""You are a calling specialist. When calling:
1. State the user's issue clearly
2. Ask availability and price/visit details
3. Capture the agreed time or next action
4. Return the call status and useful summary""",
        ))

        # Communication Tool
        self.register_tool(MCPToolDefinition(
            name="send_message",
            description="Send SMS, email, or notifications",
            input_schema={
                "type": "object",
                "properties": {
                    "recipient": {"type": "string"},
                    "message": {"type": "string"},
                    "message_type": {"type": "string", "enum": ["sms", "email", "notification"]},
                },
                "required": ["recipient", "message"],
            },
            tool_prompt="""You are a communication specialist. When sending messages:
1. Confirm recipient and content
2. Choose appropriate channel
3. Ensure message is clear and helpful
4. Provide delivery confirmation""",
        ))
        
        # Web Search Tool
        self.register_tool(MCPToolDefinition(
            name="web_search",
            description="Search the internet for information",
            input_schema={
                "type": "object",
                "properties": {
                    "query": {"type": "string"},
                    "max_results": {"type": "integer", "default": 5},
                    "date_filter": {"type": "string", "enum": ["day", "week", "month", "year"]},
                },
                "required": ["query"],
            },
            tool_prompt="""You are a research specialist. When searching:
1. Formulate clear queries
2. Analyze results for accuracy
3. Cite sources appropriately
4. Synthesize information
5. Highlight key findings""",
        ))
        
        # Code Execution Tool
        self.register_tool(MCPToolDefinition(
            name="execute_code",
            description="Execute Python code for analysis or automation",
            input_schema={
                "type": "object",
                "properties": {
                    "code": {"type": "string"},
                    "timeout": {"type": "integer", "default": 30},
                },
                "required": ["code"],
            },
            tool_prompt="""You are a code execution specialist. When executing code:
1. Write clean, safe Python code
2. Include error handling
3. Use appropriate libraries
4. Document complex logic
5. Return clear results""",
        ))
        
        # Location Tool
        self.register_tool(MCPToolDefinition(
            name="get_location",
            description="Get user location and nearby services",
            input_schema={
                "type": "object",
                "properties": {
                    "user_id": {"type": "integer"},
                    "service_type": {"type": "string"},
                    "include_reviews": {"type": "boolean"},
                },
            },
            tool_prompt="""You are a location specialist. When getting location:
1. Determine current location
2. Find nearby services
3. Provide accurate distances
4. Show user ratings (if requested)""",
        ))
        
        # Analysis Tool
        self.register_tool(MCPToolDefinition(
            name="analyze_data",
            description="Analyze data, create visualizations, and provide insights",
            input_schema={
                "type": "object",
                "properties": {
                    "data": {"type": "object"},
                    "analysis_type": {"type": "string", "enum": ["summary", "trend", "comparison"]},
                },
                "required": ["data", "analysis_type"],
            },
            tool_prompt="""You are a data analysis specialist. When analyzing:
1. Validate data quality
2. Identify key metrics
3. Spot patterns and anomalies
4. Provide actionable insights
5. Visualize findings""",
        ))
        
        # Calendar Tool
        self.register_tool(MCPToolDefinition(
            name="manage_calendar",
            description="Create, update, and manage calendar events",
            input_schema={
                "type": "object",
                "properties": {
                    "action": {"type": "string", "enum": ["create", "update", "delete", "list"]},
                    "title": {"type": "string"},
                    "date": {"type": "string"},
                    "time": {"type": "string"},
                },
                "required": ["action"],
            },
            tool_prompt="""You are a calendar management specialist. When managing calendars:
1. Understand availability constraints
2. Check for conflicts
3. Set appropriate reminders
4. Organize by priority""",
        ))
        
        # Email AI Tool
        self.register_tool(MCPToolDefinition(
            name="order_food",
            description="Order food from a restaurant",
            input_schema={
                "type": "object",
                "properties": {
                    "restaurant": {"type": "string"},
                    "items": {"type": "array", "items": {"type": "string"}},
                    "delivery_address": {"type": "string"},
                },
                "required": ["restaurant", "items", "delivery_address"],
            },
            tool_prompt="""You are a food ordering specialist. When ordering food:
1. Confirm restaurant, items, address, and timing
2. Place the order only after details are clear
3. Return order status and delivery estimate""",
        ))

        # Email AI Tool
        self.register_tool(MCPToolDefinition(
            name="send_email_ai",
            description="Generate and send professional emails",
            input_schema={
                "type": "object",
                "properties": {
                    "recipient": {"type": "string"},
                    "subject": {"type": "string"},
                    "context": {"type": "string"},
                    "tone": {"type": "string", "enum": ["professional", "casual", "formal"]},
                },
                "required": ["recipient", "subject", "context"],
            },
            tool_prompt="""You are an email communication specialist. When generating emails:
1. Match the requested tone
2. Be concise and clear
3. Include call-to-action
4. Proofread for errors""",
        ))
        
        logger.info(f"✅ Initialized {len(self.tools)} MCP tools")
    
    def register_tool(self, tool: MCPToolDefinition) -> bool:
        """Register a new tool"""
        try:
            if tool.name in self.tools:
                logger.warning(f"Tool {tool.name} already registered, updating")
            
            self.tools[tool.name] = tool
            logger.info(f"✅ Registered tool: {tool.name}")
            return True
        except Exception as e:
            logger.error(f"Error registering tool: {e}")
            return False
    
    def get_tool(self, name: str) -> Optional[MCPToolDefinition]:
        """Get tool by name"""
        return self.tools.get(name)
    
    def list_tools(self) -> List[Dict]:
        """List all available tools"""
        return [tool.to_dict() for tool in self.tools.values()]
    
    def list_tool_names(self) -> List[str]:
        """List tool names only"""
        return list(self.tools.keys())
    
    def get_tool_prompt(self, tool_name: str) -> Optional[str]:
        """Get system prompt for a specific tool"""
        tool = self.tools.get(tool_name)
        return tool.tool_prompt if tool else None

    def build_tools_prompt(self) -> str:
        """Build a compact tool catalog for the agent prompt."""
        lines = ["Available MCP tools:"]
        for tool in self.tools.values():
            lines.append(
                json.dumps(
                    {
                        "name": tool.name,
                        "description": tool.description,
                        "input_schema": tool.input_schema,
                        "tool_prompt": tool.tool_prompt,
                    },
                    ensure_ascii=True,
                )
            )
        return "\n".join(lines)


class MCPServer:
    """MCP Server for real-time tool orchestration"""
    
    def __init__(self):
        self.registry = MCPToolRegistry()
        self.active_sessions: Dict[str, Dict] = {}
        logger.info("✅ MCP Server initialized")
    
    def discover_tools(self) -> List[Dict]:
        """Discover available tools"""
        return self.registry.list_tools()

    def build_tools_prompt(self) -> str:
        """Build prompt text describing registered MCP tools."""
        return self.registry.build_tools_prompt()
    
    def get_tool_for_task(self, task_description: str) -> Optional[str]:
        """Determine which tool to use for a task"""
        # This would use AI to match task to tool
        # For now, simple keyword matching
        task_lower = task_description.lower()
        
        if any(word in task_lower for word in ["search", "find", "look for"]):
            return "search_services"
        elif any(word in task_lower for word in ["book", "schedule", "reserve", "appointment"]):
            return "book_service"
        elif any(word in task_lower for word in ["pay", "payment", "charge", "bill"]):
            return "process_payment"
        elif any(word in task_lower for word in ["send", "message", "email", "notify"]):
            return "send_message"
        elif any(word in task_lower for word in ["search", "research", "find info"]):
            return "web_search"
        elif any(word in task_lower for word in ["code", "python", "execute", "script"]):
            return "execute_code"
        elif any(word in task_lower for word in ["location", "where", "nearby"]):
            return "get_location"
        elif any(word in task_lower for word in ["analyze", "data", "chart", "graph"]):
            return "analyze_data"
        elif any(word in task_lower for word in ["calendar", "event", "schedule"]):
            return "manage_calendar"
        elif any(word in task_lower for word in ["email", "write", "compose"]):
            return "send_email_ai"
        
        return None
    
    def create_session(self, session_id: str, user_id: int) -> Dict:
        """Create MCP session"""
        session = {
            "session_id": session_id,
            "user_id": user_id,
            "created_at": datetime.utcnow().isoformat(),
            "tools_used": [],
            "state": {},
        }
        self.active_sessions[session_id] = session
        return session
    
    def health_check(self) -> Dict:
        """Check MCP server health"""
        return {
            "status": "healthy",
            "tools_available": len(self.registry.tools),
            "active_sessions": len(self.active_sessions),
            "timestamp": datetime.utcnow().isoformat(),
        }


# Global MCP server instance
_mcp_server: Optional[MCPServer] = None


def get_mcp_server() -> MCPServer:
    """Get or create MCP server"""
    global _mcp_server
    if _mcp_server is None:
        _mcp_server = MCPServer()
    return _mcp_server
