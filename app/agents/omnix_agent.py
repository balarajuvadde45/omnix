"""
Base Omnix Agent - Main AI agent using LangChain and GPT-4
"""

import logging
from typing import Optional, Dict, List, Any
from langchain_openai import ChatOpenAI
from langchain_core.tools import StructuredTool
from app.tools import AVAILABLE_TOOLS, list_tools
from dotenv import load_dotenv
load_dotenv()

logger = logging.getLogger(__name__)


class OmnixAgent:
    """Omnix Agent - Universal AI assistant"""
    
    def __init__(
        self,
        model_name: str = "gpt-4o-mini",
        temperature: float = 0.7,
        max_tokens: int = 2000
    ):
        self.model_name = model_name
        self.temperature = temperature
        self.max_tokens = max_tokens
        self.llm = None
        self.agent = None
        self.tools = []
        self._initialize()
    
    def _initialize(self):
        """Initialize LLM and agent"""
        try:
            # Initialize OpenAI LLM
            self.llm = ChatOpenAI(
                model_name=self.model_name,
                temperature=self.temperature,
                max_tokens=self.max_tokens
            )
            
            # Convert tools to LangChain format
            self.tools = self._convert_tools()
            
            logger.info(f"Omnix Agent initialized with {len(self.tools)} tools")
        except Exception as e:
            logger.error(f"Error initializing agent: {e}")
            raise
    
    def _convert_tools(self) -> List[StructuredTool]:
        """Convert internal tools to LangChain Tool format"""
        tools = []
        for tool_name, tool in AVAILABLE_TOOLS.items():
            # Create a simple structured tool wrapper
            lang_tool = StructuredTool.from_function(
                func=self._tool_wrapper(tool),
                name=tool_name,
                description=getattr(tool, 'description', f"{tool_name} tool")
            )
            tools.append(lang_tool)
        return tools
    
    def _tool_wrapper(self, tool):
        """Wrap tool for async execution (LangChain compatibility)"""
        async def wrapper(**kwargs):
            return await tool.execute(**kwargs)
        
        # Return sync wrapper for LangChain
        def sync_wrapper(**kwargs):
            import asyncio
            return asyncio.run(wrapper(**kwargs))
        
        return sync_wrapper
    
    async def handle_conversation(
        self,
        user_id: int,
        message: str,
        conversation_history: Optional[List[Dict[str, str]]] = None
    ) -> Dict[str, Any]:
        """Process user message and generate response"""
        try:
            logger.info(f"Processing message from user {user_id}: {message}")
            
            # Build context
            context = self._build_context(conversation_history or [])
            
            # Generate response
            response = await self._generate_response(message, context)
            
            return {
                "success": True,
                "response": response.get("text", ""),
                "tools_used": response.get("tools", []),
                "next_steps": response.get("next_steps", [])
            }
        except Exception as e:
            logger.error(f"Error in conversation: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def _build_context(self, conversation_history: List[Dict[str, str]]) -> str:
        """Build context from conversation history"""
        context = "Previous conversation:\n"
        for msg in conversation_history[-5:]:  # Last 5 messages
            context += f"{msg['role']}: {msg['content']}\n"
        return context
    
    async def _generate_response(self, message: str, context: str) -> Dict[str, Any]:
        """Generate AI response using LangChain LLM"""
        try:
            # Build prompt
            system_prompt = """You are Omnix, a universal AI assistant capable of handling any user request.

You have access to these tools:
- search_tool: Search the internet
- location_tool: Find nearby services
- booking_tool: Book appointments
- payment_tool: Process payments
- call_tool: Make phone calls
- message_tool: Send messages
- food_tool: Order food

When responding:
1. Understand what the user is asking
2. Provide helpful, specific information
3. Suggest next steps they could take
4. Keep responses concise and friendly

Current context:
""" + context
            
            # Call LLM
            messages = [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": message}
            ]
            
            llm_response = self.llm.invoke(messages)
            response_text = llm_response.content
            
            # Suggest relevant tools based on message
            tools_suggested = self._suggest_tools(message)
            next_steps = self._suggest_next_steps(message, response_text)
            
            return {
                "text": response_text,
                "tools": tools_suggested,
                "next_steps": next_steps
            }
        except Exception as e:
            logger.error(f"Error generating response: {e}")
            # Fallback response if LLM fails
            return {
                "text": f"I received your message: '{message}'. I'm ready to help! Please note: Full agent integration requires proper API key configuration.",
                "tools": self._suggest_tools(message),
                "next_steps": ["Check API status", "Verify OpenAI key is set"]
            }
    
    def _suggest_tools(self, message: str) -> List[str]:
        """Suggest tools based on user message"""
        message_lower = message.lower()
        tools = []
        
        if any(word in message_lower for word in ["find", "search", "near", "location", "where", "plumber", "restaurant"]):
            tools.append("location_tool")
        
        if any(word in message_lower for word in ["book", "appointment", "schedule", "reserve"]):
            tools.append("booking_tool")
        
        if any(word in message_lower for word in ["pay", "payment", "charge", "cost"]):
            tools.append("payment_tool")
        
        if any(word in message_lower for word in ["call", "phone", "contact"]):
            tools.append("call_tool")
        
        if any(word in message_lower for word in ["message", "text", "send"]):
            tools.append("message_tool")
        
        if any(word in message_lower for word in ["food", "order", "pizza", "restaurant", "eat"]):
            tools.append("food_tool")
        
        if any(word in message_lower for word in ["search", "research", "find info", "what is"]):
            tools.append("search_tool")
        
        return list(set(tools)) if tools else ["search_tool"]
    
    def _suggest_next_steps(self, message: str, response: str) -> List[str]:
        """Suggest next steps for user"""
        message_lower = message.lower()
        steps = []
        
        if any(word in message_lower for word in ["book", "appointment", "schedule"]):
            steps.append("Would you like me to book this appointment?")
            steps.append("What date/time works best for you?")
        
        if any(word in message_lower for word in ["find", "search", "near"]):
            steps.append("Ready to show you more details?")
            steps.append("Would you like directions?")
        
        if any(word in message_lower for word in ["order", "food"]):
            steps.append("Should I proceed with the order?")
            steps.append("Any special requests?")
        
        if not steps:
            steps.append("Is there anything else I can help with?")
            steps.append("Would you like more details?")
        
        return steps
    
    def get_available_tools(self) -> List[Dict[str, str]]:
        """Get list of available tools"""
        return list_tools()


# Global agent instance
_omnix_agent: Optional[OmnixAgent] = None


def get_omnix_agent() -> OmnixAgent:
    """Get or create Omnix Agent instance"""
    global _omnix_agent
    if _omnix_agent is None:
        _omnix_agent = OmnixAgent()
    return _omnix_agent
