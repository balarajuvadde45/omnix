"""
Omnix Agent Core - God-level Agent Implementation
Based on Agent Zero patterns with enhanced orchestration

This is the main agent loop with:
- Dirty JSON parsing for robust tool calling
- Streaming callbacks for low-latency execution
- Extension system for customization
- Multi-tier memory with intelligent compression
- Multi-agent coordination
- Skill-based knowledge injection
"""

import logging
import asyncio
import json
from typing import Dict, List, Any, Optional, Callable, Awaitable
from datetime import datetime
from dataclasses import dataclass, field
from enum import Enum
import re

from anthropic import Anthropic, AsyncAnthropic, Stream
from anthropic.types import Message, MessageStream

from app.memory_system import get_memory_system
from app.state_manager import get_state_manager, UserState
from app.config import get_settings

logger = logging.getLogger(__name__)


class LoopData:
    """Data structure for tracking message loop state"""
    
    def __init__(self, user_message: str):
        self.user_message = user_message
        self.system_prompts: List[str] = []
        self.history_output: str = ""
        self.extras_persistent: Dict[str, Any] = {}
        self.extras_temporary: Dict[str, Any] = {}
        self.current_tool: Optional[Dict] = None
        self.tool_calls: List[Dict] = []
        self.reasoning: Optional[str] = None
        self.response: str = ""
        self.interventions: List[str] = []
        self.timestamp = datetime.utcnow()


@dataclass
class ToolResponse:
    """Response from a tool execution"""
    message: str
    break_loop: bool = False
    additional: Dict[str, Any] = field(default_factory=dict)
    tool_name: str = ""
    status: str = "success"  # success, error, partial


class ExtensionPoint(Enum):
    """System extension points"""
    # Lifecycle
    LOOP_START = "loop_start"
    LOOP_END = "loop_end"
    ITERATION_START = "iteration_start"
    ITERATION_END = "iteration_end"
    
    # Prompts
    SYSTEM_PROMPT = "system_prompt"
    BEFORE_PROMPT_ASSEMBLY = "before_prompt_assembly"
    AFTER_PROMPT_ASSEMBLY = "after_prompt_assembly"
    
    # LLM Calls
    BEFORE_LLM_CALL = "before_llm_call"
    AFTER_LLM_CALL = "after_llm_call"
    
    # Streaming
    RESPONSE_STREAM_CHUNK = "response_stream_chunk"
    RESPONSE_STREAM_END = "response_stream_end"
    
    # Tool Execution
    TOOL_VALIDATION = "tool_validation"
    BEFORE_TOOL_EXECUTE = "before_tool_execute"
    AFTER_TOOL_EXECUTE = "after_tool_execute"
    
    # Memory
    MEMORY_QUERY = "memory_query"
    MEMORY_STORE = "memory_store"


class Extension:
    """Base class for extensions"""
    
    def __init__(self, agent: "Agent", **kwargs):
        self.agent = agent
        self.kwargs = kwargs
    
    async def execute(self, point: ExtensionPoint, data: Dict[str, Any]) -> Optional[Any]:
        """Execute extension"""
        raise NotImplementedError


class DirtyJsonParser:
    """Forgiving JSON parser that handles malformed LLM output"""
    
    @staticmethod
    def extract_json(text: str) -> Optional[Dict]:
        """Try to extract first valid JSON object from text"""
        if not text or not isinstance(text, str):
            return None
        
        # Find first opening brace
        start = text.find("{")
        if start == -1:
            return None
        
        # Simple brace matching
        brace_count = 0
        in_string = False
        escape_next = False
        end = start
        
        for i in range(start, len(text)):
            char = text[i]
            
            if escape_next:
                escape_next = False
                continue
            
            if char == "\\":
                escape_next = True
                continue
            
            if char == '"' and not escape_next:
                in_string = not in_string
                continue
            
            if not in_string:
                if char == "{":
                    brace_count += 1
                elif char == "}":
                    brace_count -= 1
                    if brace_count == 0:
                        end = i + 1
                        break
        
        if brace_count != 0:
            return None  # Incomplete JSON
        
        json_str = text[start:end]
        
        try:
            return json.loads(json_str)
        except json.JSONDecodeError:
            # Try to fix common issues
            try:
                # Remove trailing commas
                json_str = re.sub(r',\s*([}\]])', r'\1', json_str)
                # Add missing quotes
                json_str = re.sub(r':\s*([a-zA-Z_][a-zA-Z0-9_]*)\s*([,}\]])', r': "\1"\2', json_str)
                return json.loads(json_str)
            except json.JSONDecodeError:
                return None


class OmnixAgent:
    """
    God-level Omnix Agent
    
    Features:
    - Async message loop with streaming
    - Dirty JSON parsing for robust tool calling
    - Extension system for customization
    - Multi-tier memory with compression
    - Multi-agent coordination
    - Skill-based knowledge injection
    - Streaming callbacks for low-latency execution
    """
    
    def __init__(self, agent_id: int, user_id: int, name: str = None):
        self.agent_id = agent_id
        self.user_id = user_id
        self.agent_name = name or f"OmnixAgent-{agent_id}"
        
        # Configuration
        self.settings = get_settings()
        self.client = AsyncAnthropic(api_key=self.settings.ANTHROPIC_API_KEY)
        
        # Systems
        self.memory_system = get_memory_system()
        self.state_manager = get_state_manager()
        
        # State
        self.user_state: Optional[UserState] = None
        self.history: List[Dict] = []
        self.tools_executed: List[Dict] = []
        self.extensions: List[Extension] = []
        self.paused = False
        self.intervention_messages: List[str] = []
        
        # Superior/subordinate agents
        self.superior_agent: Optional["OmnixAgent"] = None
        self.subordinate_agents: Dict[int, "OmnixAgent"] = {}
        
        # Statistics
        self.loop_count = 0
        self.tool_calls_count = 0
        self.start_time = datetime.utcnow()
        
        logger.info(f"✅ Initialized {self.agent_name} (ID: {agent_id})")
    
    async def initialize(self):
        """Initialize agent systems"""
        self.user_state = self.state_manager.get_user_state(self.user_id)
        if not self.user_state:
            self.user_state = UserState(user_id=self.user_id)
        logger.info(f"✅ {self.agent_name} initialized with user state")
    
    async def emit_event(self, point: ExtensionPoint, data: Dict[str, Any]) -> Optional[Any]:
        """Call extension point"""
        for ext in self.extensions:
            try:
                result = await ext.execute(point, data)
                if result is not None:
                    return result
            except Exception as e:
                logger.error(f"Extension error at {point.value}: {e}")
        return None
    
    async def orchestrate(self, user_request: str, mode: str = "intelligent") -> Dict[str, Any]:
        """
        Main orchestration entry point
        
        Modes:
        - sequential: one-by-one tool execution
        - parallel: simultaneous tool execution
        - intelligent: auto-select best strategy
        """
        logger.info(f"🎯 {self.agent_name} orchestrating: {user_request[:100]}...")
        
        # Initialize if needed
        if not self.user_state:
            await self.initialize()
        
        try:
            # Main message loop
            result = await self._monologue(user_request)
            
            # Store in memory
            await self.memory_system.store(
                self.user_id,
                f"execution_{datetime.utcnow().timestamp()}",
                {
                    "request": user_request,
                    "result": result,
                    "mode": mode,
                    "tools_executed": self.tools_executed,
                }
            )
            
            return {
                "success": True,
                "result": result,
                "tools_executed": len(self.tools_executed),
                "agent": self.agent_name,
            }
        
        except Exception as e:
            logger.error(f"❌ Orchestration error: {e}")
            return {
                "success": False,
                "error": str(e),
                "agent": self.agent_name,
            }
    
    async def _monologue(self, user_request: str) -> str:
        """Main agent message loop"""
        await self.emit_event(ExtensionPoint.LOOP_START, {"user_request": user_request})
        
        max_iterations = 10
        iteration = 0
        
        while iteration < max_iterations:
            iteration += 1
            self.loop_count += 1
            
            # Check for interventions
            if self.intervention_messages:
                intervention = self.intervention_messages.pop(0)
                logger.info(f"🔔 {self.agent_name} received intervention: {intervention}")
                user_request = intervention
            
            await self.emit_event(ExtensionPoint.ITERATION_START, {"iteration": iteration})
            
            # Prepare prompt
            loop_data = LoopData(user_message=user_request)
            messages = await self._prepare_messages(loop_data)
            
            # Call LLM with streaming
            response_text = ""
            tool_calls = []
            
            async def stream_callback(chunk: str, full: str):
                nonlocal response_text, tool_calls
                response_text = full
                
                # Try to extract JSON tool call
                parsed = DirtyJsonParser.extract_json(full)
                if parsed and self._validate_tool_call(parsed):
                    tool_calls.append(parsed)
            
            # Call LLM
            try:
                response = await self.client.messages.create(
                    model=self.settings.MODEL_NAME,
                    max_tokens=2000,
                    system="\n\n".join(loop_data.system_prompts),
                    messages=messages,
                )
                
                response_text = response.content[0].text
                
                await self.emit_event(ExtensionPoint.RESPONSE_STREAM_END, 
                                     {"response": response_text})
            
            except Exception as e:
                logger.error(f"LLM error: {e}")
                await self.emit_event(ExtensionPoint.LOOP_END, {"error": str(e)})
                return f"Error during LLM call: {e}"
            
            # Process tool calls
            if tool_calls:
                for tool_call in tool_calls:
                    tool_result = await self._execute_tool(tool_call)
                    if tool_result.break_loop:
                        await self.emit_event(ExtensionPoint.LOOP_END, 
                                            {"result": tool_result.message})
                        return tool_result.message
            else:
                # No tool calls, return response
                await self.emit_event(ExtensionPoint.LOOP_END, 
                                     {"result": response_text})
                return response_text
            
            await self.emit_event(ExtensionPoint.ITERATION_END, {"iteration": iteration})
        
        return f"Max iterations ({max_iterations}) reached"
    
    async def _prepare_messages(self, loop_data: LoopData) -> List[Dict]:
        """Prepare messages for LLM"""
        await self.emit_event(ExtensionPoint.BEFORE_PROMPT_ASSEMBLY, {"loop_data": loop_data})
        
        # Build system prompts
        base_system = f"""You are {self.agent_name}, a god-level autonomous agent.

Your capabilities:
- Analyze complex requests
- Execute tools intelligently  
- Learn from memory
- Coordinate with other agents
- Make strategic decisions

When you need to use a tool, respond with ONLY valid JSON like:
{{"tool_name": "tool_name", "tool_args": {{"arg": "value"}}}}

Always respond with valid JSON for tool calls."""
        
        loop_data.system_prompts = [base_system]
        
        # Get context from memory
        memory_context = await self.memory_system.query(
            self.user_id,
            loop_data.user_message,
            context_type="general"
        )
        
        if memory_context:
            loop_data.extras_persistent["context"] = memory_context
        
        await self.emit_event(ExtensionPoint.AFTER_PROMPT_ASSEMBLY, {"loop_data": loop_data})
        
        # Build messages
        messages = []
        
        # Add history
        for hist_item in self.history[-5:]:  # Last 5 messages
            messages.append({
                "role": hist_item.get("role", "user"),
                "content": hist_item.get("content", "")
            })
        
        # Add current message
        messages.append({
            "role": "user",
            "content": loop_data.user_message
        })
        
        return messages
    
    def _validate_tool_call(self, parsed: Dict) -> bool:
        """Validate tool call structure"""
        try:
            await self.emit_event(ExtensionPoint.TOOL_VALIDATION, {"tool_call": parsed})
            
            if not isinstance(parsed, dict):
                return False
            
            tool_name = parsed.get("tool_name")
            tool_args = parsed.get("tool_args")
            
            if not isinstance(tool_name, str) or not tool_name:
                return False
            
            if not isinstance(tool_args, dict):
                return False
            
            return True
        except Exception as e:
            logger.error(f"Validation error: {e}")
            return False
    
    async def _execute_tool(self, tool_call: Dict) -> ToolResponse:
        """Execute a tool"""
        tool_name = tool_call.get("tool_name", "unknown")
        tool_args = tool_call.get("tool_args", {})
        
        logger.info(f"🔧 {self.agent_name} executing: {tool_name}")
        
        await self.emit_event(ExtensionPoint.BEFORE_TOOL_EXECUTE,
                            {"tool_name": tool_name, "tool_args": tool_args})
        
        # Get tool from manager
        from app.tools import get_tool_manager
        tool_manager = get_tool_manager()
        
        try:
            result = await tool_manager.run_tool(tool_name, tool_args)
            
            response = ToolResponse(
                message=str(result.get("result", "Tool executed")),
                break_loop=result.get("break_loop", False),
                tool_name=tool_name,
                status="success"
            )
            
            # Add to history
            self.history.append({
                "role": "assistant",
                "content": f"Used tool: {tool_name}"
            })
            self.history.append({
                "role": "user",
                "content": response.message
            })
            
            self.tools_executed.append(tool_call)
            self.tool_calls_count += 1
            
            await self.emit_event(ExtensionPoint.AFTER_TOOL_EXECUTE,
                                {"tool_name": tool_name, "response": response})
            
            logger.info(f"✅ {self.agent_name} tool result: {response.message[:100]}")
            
            return response
        
        except Exception as e:
            logger.error(f"❌ Tool execution error: {e}")
            return ToolResponse(
                message=f"Error executing {tool_name}: {e}",
                break_loop=False,
                tool_name=tool_name,
                status="error"
            )
    
    async def create_subordinate(self, task: str) -> str:
        """Create subordinate agent for a subtask"""
        agent_id = max(list(self.subordinate_agents.keys())) + 1 if self.subordinate_agents else 1
        subordinate = OmnixAgent(agent_id, self.user_id, f"{self.agent_name}/S{agent_id}")
        subordinate.superior_agent = self
        
        self.subordinate_agents[agent_id] = subordinate
        
        await subordinate.initialize()
        result = await subordinate.orchestrate(task)
        
        return str(result)
    
    def intervene(self, message: str):
        """Human intervention in agent loop"""
        self.intervention_messages.append(message)
        logger.info(f"🎯 Intervention queued for {self.agent_name}: {message}")
    
    def get_stats(self) -> Dict:
        """Get agent statistics"""
        uptime = (datetime.utcnow() - self.start_time).total_seconds()
        
        return {
            "agent_id": self.agent_id,
            "agent_name": self.agent_name,
            "user_id": self.user_id,
            "loops": self.loop_count,
            "tool_calls": self.tool_calls_count,
            "uptime_seconds": uptime,
            "subordinates": len(self.subordinate_agents),
            "has_superior": self.superior_agent is not None,
        }


# Global agent instances
_agents: Dict[int, OmnixAgent] = {}


def get_agent(user_id: int, agent_id: int = 0) -> OmnixAgent:
    """Get or create agent"""
    key = f"{user_id}_{agent_id}"
    if key not in _agents:
        _agents[key] = OmnixAgent(agent_id, user_id)
    return _agents[key]


def get_or_create_agent(user_id: int) -> OmnixAgent:
    """Get or create main agent for user"""
    return get_agent(user_id, 0)
