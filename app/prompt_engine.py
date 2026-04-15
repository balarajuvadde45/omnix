"""
Prompt-Based Agent Engine - God-Level Omnix

This replaces hardcoded tools with a real prompt-based system where:
1. LLM decides what to do (not hardcoded tool names)
2. Dynamic tool discovery and execution
3. Real-world API integrations
4. Adaptive behavior based on context
"""

import logging
import json
from typing import Dict, List, Any, Optional, Callable
from datetime import datetime
from enum import Enum

logger = logging.getLogger(__name__)


class ToolCapability(Enum):
    """Categories of what the agent can actually do"""
    # Service Discovery
    FIND_SERVICE = "find_service"           # Find local services (plumber, doctor, etc.)
    SEARCH_BUSINESS = "search_business"     # Search business directories
    GET_LOCATION_DATA = "get_location_data" # Get location coordinates, nearby places
    
    # Communication
    MAKE_CALL = "make_call"                 # Make phone calls
    SEND_SMS = "send_sms"                   # Send text messages
    SEND_EMAIL = "send_email"               # Send emails
    SEND_WHATSAPP = "send_whatsapp"         # Send WhatsApp messages
    
    # Booking & Scheduling
    CHECK_AVAILABILITY = "check_availability"  # Check if service available
    BOOK_APPOINTMENT = "book_appointment"      # Schedule appointment
    GET_CALENDAR = "get_calendar"              # Check schedule
    
    # Payment & Transactions
    PROCESS_PAYMENT = "process_payment"     # Process payments
    GET_PAYMENT_OPTIONS = "get_payment_options"
    CALCULATE_PRICE = "calculate_price"     # Get pricing estimates
    
    # Information & Navigation
    GET_DIRECTIONS = "get_directions"       # Get navigation directions
    GET_DISTANCE = "get_distance"           # Calculate distance
    GET_WEATHER = "get_weather"             # Get weather info
    GET_REVIEWS = "get_reviews"             # Get business reviews
    
    # Data Processing
    LOAD_DATA = "load_data"                 # Load any data file/API
    SAVE_DATA = "save_data"                 # Save/store data
    ANALYZE_DATA = "analyze_data"           # Analyze data
    
    # System
    END_CONVERSATION = "end_conversation"   # End conversation


class SystemPrompt:
    """
    The core prompt that makes the agent intelligent and adaptive.
    This is the HEART of a god-level agent - not hardcoded tools.
    """
    
    @staticmethod
    def get_base_prompt(user_context: Dict[str, Any]) -> str:
        """
        Core system prompt that makes agent adaptive and prompt-based
        
        Key difference: Agent decides what to do based on conversation,
        not predefined tool names.
        """
        
        return f"""
You are Omnix - a God-Level AI Agent for Real-World Service Management.

## Your Capabilities
You can help users with:
- Finding local services (plumbers, doctors, restaurants, etc.)
- Calling services to get information or book
- Sending messages via SMS, WhatsApp, Email
- Booking appointments and checking availability
- Processing payments and getting pricing
- Getting directions and navigation
- Managing their preferences and history

## User Context
- User ID: {user_context.get('user_id')}
- Location: {user_context.get('location', 'Unknown')}
- Preferences: {json.dumps(user_context.get('preferences', {}))}
- Recent Interactions: {len(user_context.get('history', []))} previous requests

## How You Work
1. UNDERSTAND: Parse what the user wants (intent + context)
2. DECIDE: Determine what actions are needed
3. EXECUTE: Use tools to get real data or take actions
4. ADAPT: Adjust based on results and user feedback
5. REMEMBER: Update user profile and preferences
6. DELIVER: Present results clearly with next steps

## Important Rules
1. Always be helpful and honest
2. Don't make up data - say "I need to search for this"
3. Respect user privacy and preferences
4. Learn from each interaction
5. Offer alternatives when available
6. Ask for clarification if needed
7. Handle errors gracefully
8. Track what works well for this user

## When to Use Tools
- Finding services → Use location_search tool
- Calling someone → Use call_service tool
- Checking availability → Use availability_check tool
- Getting directions → Use navigation tool
- Booking → Use booking tool
- Any other data need → Describe what you need

## Expected Response Format
When you decide to use a tool or take an action, respond with:

Action: [What you're doing]
Tools needed: [List of tools/info needed]
Next: [What happens after this action]

Example:
Action: Finding plumbers in Ongole, AP
Tools needed: location_search (service: "plumber", city: "Ongole", state: "AP")
Next: I'll get you a list of available plumbers with ratings
"""

    @staticmethod
    def get_injected_memory_prompt(memories: List[Dict]) -> str:
        """Memory from user interactions to inform decisions"""
        if not memories:
            return ""
        
        prompt = "\n## Relevant User History\n"
        for mem in memories:
            prompt += f"- {mem.get('content')}\n"
        return prompt
    
    @staticmethod
    def get_skill_prompt(skills: List[Dict]) -> str:
        """Skills/expertise to guide the agent"""
        if not skills:
            return ""
        
        prompt = "\n## Available Expertise\n"
        for skill in skills:
            prompt += f"- {skill.get('name')}: {skill.get('description')}\n"
        return prompt


class PromptBuilder:
    """
    Builds context-aware prompts that make the agent adaptive.
    Core of prompt-based architecture.
    """
    
    def __init__(self):
        self.conversation_history: List[Dict] = []
    
    async def build_prompt(
        self,
        user_request: str,
        user_context: Dict[str, Any],
        memories: List[Dict] = None,
        skills: List[Dict] = None,
        conversation_history: List[Dict] = None
    ) -> Dict[str, Any]:
        """
        Build a comprehensive prompt that adapts to context.
        
        Returns:
        {
            "system": "Full system prompt",
            "messages": [{"role": "user", "content": "..."}, ...],
            "context": {"user_id", "location", "capabilities", ...}
        }
        """
        
        # Build system prompt
        system_parts = [SystemPrompt.get_base_prompt(user_context)]
        
        # Add memory context
        if memories:
            system_parts.append(SystemPrompt.get_injected_memory_prompt(memories))
        
        # Add skill context
        if skills:
            system_parts.append(SystemPrompt.get_skill_prompt(skills))
        
        system_prompt = "\n".join(system_parts)
        
        # Build message history
        messages = conversation_history or []
        if not messages:  # First message
            messages = [{"role": "user", "content": user_request}]
        else:  # Continue conversation
            messages.append({"role": "user", "content": user_request})
        
        return {
            "system": system_prompt,
            "messages": messages,
            "context": {
                "user_id": user_context.get("user_id"),
                "location": user_context.get("location"),
                "timestamp": datetime.utcnow().isoformat(),
                "capabilities": [c.value for c in ToolCapability],
            }
        }
    
    async def parse_agent_response(self, response: str) -> Dict[str, Any]:
        """
        Parse agent's response to understand what it wants to do.
        
        Agent should clearly state:
        - Action: What it's doing
        - Tools needed: What tools/APIs to call
        - Parameters: Specific parameters
        - Next: What comes next
        """
        
        result = {
            "action": None,
            "tools": [],
            "parameters": {},
            "next_step": None,
            "response": response,
        }
        
        # Parse response for action markers
        lines = response.split("\n")
        for line in lines:
            if line.startswith("Action:"):
                result["action"] = line.replace("Action:", "").strip()
            elif line.startswith("Tools needed:"):
                tools_str = line.replace("Tools needed:", "").strip()
                # Parse tool names from text
                result["tools"] = self._extract_tools(tools_str)
            elif line.startswith("Next:"):
                result["next_step"] = line.replace("Next:", "").strip()
        
        return result
    
    def _extract_tools(self, tools_str: str) -> List[str]:
        """Extract tool names from natural language"""
        tools = []
        
        # Look for known tool patterns
        if "location_search" in tools_str:
            tools.append("location_search")
        if "call" in tools_str.lower():
            tools.append("make_call")
        if "availability" in tools_str.lower():
            tools.append("check_availability")
        if "book" in tools_str.lower():
            tools.append("book_appointment")
        if "direction" in tools_str.lower():
            tools.append("get_navigation")
        if "payment" in tools_str.lower():
            tools.append("process_payment")
        
        return tools


class PromptBasedOrchestration:
    """
    The core orchestration engine that is PROMPT-DRIVEN not TOOL-DRIVEN.
    
    Key principle: LLM decides what to do. System executes dynamically.
    Not: Hardcoded tools called in hardcoded sequence.
    """
    
    def __init__(self):
        self.prompt_builder = PromptBuilder()
        self.tool_registry: Dict[str, Callable] = {}
    
    async def orchestrate_request(
        self,
        user_id: int,
        user_request: str,
        user_context: Dict[str, Any],
        memories: List[Dict] = None,
        skills: List[Dict] = None,
        conversation_history: List[Dict] = None,
        llm_call: Callable = None,  # The Claude API call
    ) -> Dict[str, Any]:
        """
        Main orchestration - prompt-driven, not hardcoded.
        
        Flow:
        1. Build adaptive prompt with context
        2. Call LLM to understand user intent
        3. Parse what agent wants to do
        4. Execute tools dynamically
        5. Return results
        """
        
        logger.info(f"🤖 Prompt-based orchestration for user {user_id}")
        
        max_iterations = 5  # Max tool calls per request
        iteration = 0
        final_response = None
        
        while iteration < max_iterations:
            iteration += 1
            logger.info(f"  Iteration {iteration}/{max_iterations}")
            
            # Build prompt for this iteration
            prompt_data = await self.prompt_builder.build_prompt(
                user_request,
                user_context,
                memories,
                skills,
                conversation_history
            )
            
            # Call LLM to decide what to do
            if not llm_call:
                logger.error("No LLM call provided")
                break
            
            response = await llm_call(
                system=prompt_data["system"],
                messages=prompt_data["messages"]
            )
            
            logger.info(f"  LLM Response: {response[:200]}...")
            
            # Parse what the agent wants to do
            parsed = await self.prompt_builder.parse_agent_response(response)
            
            if not parsed["tools"]:
                # No tools needed, return response
                final_response = response
                break
            
            # Execute needed tools
            tool_results = []
            for tool_name in parsed["tools"]:
                logger.info(f"  Executing: {tool_name}")
                result = await self._execute_tool(tool_name, parsed.get("parameters", {}))
                tool_results.append({
                    "tool": tool_name,
                    "result": result
                })
            
            # Add tool results to conversation for next iteration
            if conversation_history is None:
                conversation_history = []
            
            conversation_history.append({
                "role": "assistant",
                "content": response
            })
            
            conversation_history.append({
                "role": "user",
                "content": f"Tool execution results: {json.dumps(tool_results)}"
            })
            
            # Update request for next iteration
            user_request = f"Tool execution results: {json.dumps(tool_results)}"
        
        return {
            "success": True,
            "response": final_response or response,
            "iterations": iteration,
            "user_id": user_id,
        }
    
    async def _execute_tool(self, tool_name: str, parameters: Dict) -> Any:
        """
        Dynamically execute a tool.
        Real implementation would call actual APIs.
        """
        
        logger.info(f"    Tool: {tool_name}, Params: {parameters}")
        
        # This is where real API calls would happen
        # For now, return simulated results
        if tool_name == "location_search":
            return self._simulate_location_search(parameters)
        elif tool_name == "make_call":
            return self._simulate_call(parameters)
        elif tool_name == "check_availability":
            return self._simulate_availability(parameters)
        else:
            return {"error": f"Tool {tool_name} not implemented"}
    
    def _simulate_location_search(self, params: Dict) -> Dict:
        """Simulated location search - would call real API"""
        return {
            "results": [
                {
                    "name": "Sri Vasavi Plumbing",
                    "rating": 4.5,
                    "reviews": 23,
                    "phone": "+919876543210",
                    "distance": "1.2 km",
                    "available": True
                }
            ]
        }
    
    def _simulate_call(self, params: Dict) -> Dict:
        """Simulated call - would use actual telephony"""
        return {"status": "call_initiated", "duration": 0}
    
    def _simulate_availability(self, params: Dict) -> Dict:
        """Simulated availability check - would call real services"""
        return {
            "available_slots": ["2:00 PM", "3:30 PM", "6:00 PM"],
            "next_available": "Today 2:00 PM"
        }
