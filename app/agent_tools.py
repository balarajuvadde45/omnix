"""
Omnix Agent Tools - LLM Tools Only

These are agent tools (LLM tools) that the agent can call.
Real-time tools (actual API calls to plumbers, food services, etc.) 
will be handled by MCP servers later.

This file defines tool schemas that the agent understands.
"""

from typing import List, Dict, Any, Optional
from dataclasses import dataclass
from enum import Enum
import logging

logger = logging.getLogger(__name__)


class ToolCategory(Enum):
    """Categories of agent tools"""
    DISCOVERY = "discovery"  # Find services/products
    INFORMATION = "information"  # Get info about something
    ANALYSIS = "analysis"  # Analyze data
    REASONING = "reasoning"  # Help reason about decisions


@dataclass
class ToolParameter:
    """Definition of a tool parameter"""
    name: str
    type: str  # string, integer, boolean, array, object
    description: str
    required: bool = True
    enum_values: Optional[List[str]] = None


@dataclass
class AgentTool:
    """Definition of an LLM agent tool"""
    name: str
    category: ToolCategory
    description: str
    parameters: List[ToolParameter]
    examples: Optional[List[Dict[str, str]]] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dict for LLM schema"""
        return {
            "name": self.name,
            "description": self.description,
            "category": self.category.value,
            "parameters": [
                {
                    "name": p.name,
                    "type": p.type,
                    "description": p.description,
                    "required": p.required,
                    **({"enum": p.enum_values} if p.enum_values else {})
                }
                for p in self.parameters
            ]
        }


# ============================================================================
# AGENT TOOLS (LLM Tools) - ONLY reasoning and information gathering
# ============================================================================

AGENT_TOOLS = [
    # ========== DISCOVERY TOOLS ==========
    AgentTool(
        name="service_discovery_tool",
        category=ToolCategory.DISCOVERY,
        description="Discover services (plumber, electrician, etc.) by type and location. This is an LLM tool that helps understand what services are available. Real API calls to actual services happen in MCP servers.",
        parameters=[
            ToolParameter("service_type", "string", "Type of service: plumber, electrician, restaurant, etc.", required=True),
            ToolParameter("location", "string", "Location to search: city, area, or coordinates", required=True),
            ToolParameter("preferences", "object", "Optional preferences: min_rating, price_range, availability", required=False),
        ],
        examples=[
            {
                "service_type": "plumber",
                "location": "Ongole, AP",
                "preferences": {"min_rating": 4.0}
            }
        ]
    ),
    
    AgentTool(
        name="food_discovery_tool",
        category=ToolCategory.DISCOVERY,
        description="Discover restaurants and food delivery options by cuisine and location. LLM tool for understanding food options.",
        parameters=[
            ToolParameter("cuisine_type", "string", "Cuisine type: biryani, pizza, chinese, etc.", required=True),
            ToolParameter("location", "string", "Location to search", required=True),
            ToolParameter("preferences", "object", "Optional: budget, dietary_restrictions, delivery_time", required=False),
        ]
    ),
    
    # ========== INFORMATION TOOLS ==========
    AgentTool(
        name="get_user_context_tool",
        category=ToolCategory.INFORMATION,
        description="Retrieve user's saved preferences, location history, and previous interactions from cache. Helps agent understand user context.",
        parameters=[
            ToolParameter("context_id", "string", "The context ID for this conversation", required=True),
            ToolParameter("include_history", "boolean", "Include conversation history", required=False),
        ]
    ),
    
    AgentTool(
        name="extract_intent_tool",
        category=ToolCategory.INFORMATION,
        description="Analyze user request and extract the actual intent. Helps agent understand what user really wants.",
        parameters=[
            ToolParameter("user_request", "string", "The user's request text", required=True),
            ToolParameter("conversation_context", "object", "Previous messages for context", required=False),
        ]
    ),
    
    # ========== ANALYSIS TOOLS ==========
    AgentTool(
        name="compare_options_tool",
        category=ToolCategory.ANALYSIS,
        description="Analyze and compare different options (services, restaurants, etc.) based on user criteria.",
        parameters=[
            ToolParameter("options", "array", "Array of options to compare", required=True),
            ToolParameter("criteria", "array", "Comparison criteria: rating, price, distance, etc.", required=True),
            ToolParameter("user_preferences", "object", "User's preferences to weight the comparison", required=False),
        ]
    ),
    
    AgentTool(
        name="generate_recommendations_tool",
        category=ToolCategory.ANALYSIS,
        description="Generate personalized recommendations based on user profile and preferences.",
        parameters=[
            ToolParameter("context_id", "string", "User context ID", required=True),
            ToolParameter("available_options", "array", "Options to choose from", required=True),
            ToolParameter("recommendation_type", "string", "Type: top_3, best_value, most_recommended", required=False),
        ]
    ),
    
    # ========== REASONING TOOLS ==========
    AgentTool(
        name="clarify_requirement_tool",
        category=ToolCategory.REASONING,
        description="Help clarify ambiguous user requirements by asking relevant questions.",
        parameters=[
            ToolParameter("user_request", "string", "The potentially ambiguous request", required=True),
            ToolParameter("context", "object", "Any available context about the user", required=False),
        ]
    ),
    
    AgentTool(
        name="validate_parameters_tool",
        category=ToolCategory.REASONING,
        description="Validate that parameters for a tool call are complete and correct before execution.",
        parameters=[
            ToolParameter("tool_name", "string", "Name of the tool to call", required=True),
            ToolParameter("parameters", "object", "Parameters to validate", required=True),
        ]
    ),
    
    # ========== LEARN TOOLS ==========
    AgentTool(
        name="save_user_preference_tool",
        category=ToolCategory.REASONING,
        description="Save a user preference to their cache profile for future interactions.",
        parameters=[
            ToolParameter("context_id", "string", "User context ID", required=True),
            ToolParameter("preference_key", "string", "Key for the preference", required=True),
            ToolParameter("preference_value", "string", "Value to save", required=True),
        ]
    ),
    
    AgentTool(
        name="record_interaction_tool",
        category=ToolCategory.REASONING,
        description="Record this interaction in the user's cache for learning and future personalization.",
        parameters=[
            ToolParameter("context_id", "string", "User context ID", required=True),
            ToolParameter("service_name", "string", "Service the user interacted with", required=True),
            ToolParameter("interaction_type", "string", "Type: search, book, order, etc.", required=True),
        ]
    ),
]


class AgentToolRegistry:
    """Registry and manager for agent tools"""
    
    def __init__(self):
        self.tools = {tool.name: tool for tool in AGENT_TOOLS}
    
    def get_tool(self, tool_name: str) -> Optional[AgentTool]:
        """Get a tool by name"""
        return self.tools.get(tool_name)
    
    def list_tools(self, category: Optional[ToolCategory] = None) -> List[AgentTool]:
        """List all tools, optionally filtered by category"""
        if category:
            return [t for t in self.tools.values() if t.category == category]
        return list(self.tools.values())
    
    def get_tool_schema(self, tool_name: str) -> Optional[Dict[str, Any]]:
        """Get tool schema for LLM"""
        tool = self.get_tool(tool_name)
        return tool.to_dict() if tool else None
    
    def get_all_tool_schemas(self) -> Dict[str, Any]:
        """Get all tool schemas for LLM"""
        return {
            name: tool.to_dict()
            for name, tool in self.tools.items()
        }
    
    def validate_tool_call(self, tool_name: str, parameters: Dict[str, Any]) -> tuple[bool, str]:
        """Validate a tool call request"""
        tool = self.get_tool(tool_name)
        if not tool:
            return False, f"Unknown tool: {tool_name}"
        
        # Check required parameters
        required_params = {p.name for p in tool.parameters if p.required}
        provided_params = set(parameters.keys())
        
        missing = required_params - provided_params
        if missing:
            return False, f"Missing required parameters: {', '.join(missing)}"
        
        return True, "Valid"


# Global registry instance
tool_registry = AgentToolRegistry()


def get_tools_for_prompt() -> str:
    """Get formatted tools list for system prompt"""
    tools_schema = tool_registry.get_all_tool_schemas()
    
    formatted = "## Available Agent Tools\n\n"
    
    for category in ToolCategory:
        category_tools = tool_registry.list_tools(category)
        if category_tools:
            formatted += f"### {category.value.upper()}\n\n"
            for tool in category_tools:
                formatted += f"- **{tool.name}**: {tool.description}\n"
            formatted += "\n"
    
    return formatted


if __name__ == "__main__":
    # Test script
    logging.basicConfig(level=logging.INFO)
    
    print("=== Agent Tools Registry ===\n")
    print(get_tools_for_prompt())
    
    print("\n=== Tool Schemas ===")
    for tool_name, schema in tool_registry.get_all_tool_schemas().items():
        print(f"\n{tool_name}")
        print(f"  {schema['description']}")
