"""
Main API Routes - God-level Agent System Endpoints

These routes expose all the capabilities of the God-level agent system
including orchestration, real-time tools, memory, and advanced features.
"""

import logging
from typing import Dict, Any
import asyncio
from datetime import datetime

from fastapi import APIRouter, HTTPException, Query, Body
from pydantic import BaseModel, Field

from app.orchestration import get_orchestrator, get_controller
from app.tools import get_tool_manager
from app.memory_system import get_memory_system
from app.agents import get_agent
from app.state_manager import get_state_manager

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1", tags=["agent"])


# Request/Response Models
class UserRequest(BaseModel):
    """User request model"""
    user_id: int
    request: str
    context: Dict[str, Any] = Field(default_factory=dict)
    mode: str = "intelligent"


class ToolExecutionRequest(BaseModel):
    """Tool execution request"""
    tool_name: str
    params: Dict[str, Any] = Field(default_factory=dict)


class MemoryQuery(BaseModel):
    """Memory query model"""
    user_id: int
    query: str
    context: str = "general"


class AgentResponse(BaseModel):
    """Standard agent response"""
    success: bool
    data: Dict[str, Any] = Field(default_factory=dict)
    error: str = None
    timestamp: str = None


@router.post("/orchestrate", response_model=AgentResponse)
async def orchestrate_request(request: UserRequest) -> Dict[str, Any]:
    """
    Main orchestration endpoint - routes request to appropriate agents
    
    This is the top-level endpoint that coordinates all agents to handle
    complex user requests intelligently.
    """
    try:
        orchestrator = get_orchestrator()
        
        logger.info(f"Processing orchestration request: {request.request[:50]}...")
        
        result = await orchestrator.orchestrate(
            user_request=request.request,
            user_id=request.user_id,
            mode=request.mode,
        )
        
        return AgentResponse(
            success=True,
            data=result,
            timestamp=datetime.utcnow().isoformat(),
        )
    
    except Exception as e:
        logger.error(f"Orchestration error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/tools/execute", response_model=AgentResponse)
async def execute_tool(request: ToolExecutionRequest) -> Dict[str, Any]:
    """
    Execute a specific tool
    
    Allows direct execution of MCP tools with given parameters.
    """
    try:
        tool_manager = get_tool_manager()
        
        logger.info(f"Executing tool: {request.tool_name}")
        
        result = await tool_manager.run_tool(
            request.tool_name,
            request.params,
        )
        
        return AgentResponse(
            success=True,
            data=result,
            timestamp=datetime.utcnow().isoformat(),
        )
    
    except Exception as e:
        logger.error(f"Tool execution error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/memory/store", response_model=AgentResponse)
async def store_memory(user_id: int, key: str, value: Dict[str, Any]) -> Dict[str, Any]:
    """
    Store information in memory system
    
    Stores user information in multi-tier memory (short-term, long-term, etc.)
    """
    try:
        memory_system = get_memory_system()
        
        await memory_system.store(user_id, key, value)
        
        logger.info(f"Memory stored for user {user_id}: {key}")
        
        return AgentResponse(
            success=True,
            data={"key": key, "stored": True},
            timestamp=datetime.utcnow().isoformat(),
        )
    
    except Exception as e:
        logger.error(f"Memory store error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/memory/query", response_model=AgentResponse)
async def query_memory(request: MemoryQuery) -> Dict[str, Any]:
    """
    Query the memory system
    
    Retrieves relevant memory for a given query.
    """
    try:
        memory_system = get_memory_system()
        
        result = await memory_system.query(
            user_id=request.user_id,
            query=request.query,
            context_type=request.context,
        )
        
        return AgentResponse(
            success=True,
            data=result,
            timestamp=datetime.utcnow().isoformat(),
        )
    
    except Exception as e:
        logger.error(f"Memory query error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/tools/discover", response_model=AgentResponse)
async def discover_tools() -> Dict[str, Any]:
    """
    Discover available tools
    
    Returns list of all available MCP tools and their capabilities.
    """
    try:
        tool_manager = get_tool_manager()
        tools = tool_manager.discover_tools()
        
        return AgentResponse(
            success=True,
            data={"tools": tools, "count": len(tools)},
            timestamp=datetime.utcnow().isoformat(),
        )
    
    except Exception as e:
        logger.error(f"Tool discovery error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/agents/state/{user_id}", response_model=AgentResponse)
async def get_user_state(user_id: int) -> Dict[str, Any]:
    """
    Get user state information
    
    Returns current state of the user including preferences, context, and history.
    """
    try:
        state_manager = get_state_manager()
        state = state_manager.get_user_state(user_id)
        
        return AgentResponse(
            success=True,
            data=state.to_dict() if state else {},
            timestamp=datetime.utcnow().isoformat(),
        )
    
    except Exception as e:
        logger.error(f"State retrieval error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/agents/{agent_name}/info", response_model=AgentResponse)
async def get_agent_info(agent_name: str) -> Dict[str, Any]:
    """
    Get information about a specific agent
    
    Returns capabilities, tools, and metadata for an agent.
    """
    try:
        agent = get_agent(agent_name)
        
        if not agent:
            raise ValueError(f"Agent {agent_name} not found")
        
        return AgentResponse(
            success=True,
            data={
                "agent_name": agent_name,
                "agent_type": agent.__class__.__name__,
                "capabilities": agent.capabilities if hasattr(agent, 'capabilities') else [],
            },
            timestamp=datetime.utcnow().isoformat(),
        )
    
    except Exception as e:
        logger.error(f"Agent info error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/analyze", response_model=AgentResponse)
async def analyze_request(
    user_id: int = Query(...),
    text: str = Query(...),
) -> Dict[str, Any]:
    """
    Analyze user request
    
    Uses AI to analyze request and recommend tools/actions.
    """
    try:
        orchestrator = get_orchestrator()
        
        analysis = await orchestrator._analyze_request(text, user_id)
        
        return AgentResponse(
            success=True,
            data=analysis,
            timestamp=datetime.utcnow().isoformat(),
        )
    
    except Exception as e:
        logger.error(f"Analysis error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/health", response_model=AgentResponse)
async def health_check() -> Dict[str, Any]:
    """
    Health check
    
    Returns system health and availability.
    """
    try:
        orchestrator = get_orchestrator()
        tool_manager = get_tool_manager()
        
        return AgentResponse(
            success=True,
            data={
                "status": "healthy",
                "orchestrator_ready": True,
                "tools_ready": True,
                "tool_count": len(tool_manager.discover_tools()),
            },
            timestamp=datetime.utcnow().isoformat(),
        )
    
    except Exception as e:
        logger.error(f"Health check error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/execute-chain", response_model=AgentResponse)
async def execute_chain(
    user_id: int = Query(...),
    steps: list = Body(...),
) -> Dict[str, Any]:
    """
    Execute a tool chain
    
    Executes multiple tools in sequence or parallel based on definitions.
    """
    try:
        tool_manager = get_tool_manager()
        
        results = await tool_manager.run_tool_chain(steps)
        
        return AgentResponse(
            success=True,
            data={"results": results, "step_count": len(steps)},
            timestamp=datetime.utcnow().isoformat(),
        )
    
    except Exception as e:
        logger.error(f"Chain execution error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/memory/history/{user_id}", response_model=AgentResponse)
async def get_memory_history(user_id: int) -> Dict[str, Any]:
    """
    Get user memory history
    
    Returns recent memory entries and context for user.
    """
    try:
        memory_system = get_memory_system()
        history = await memory_system.get_history(user_id)
        
        return AgentResponse(
            success=True,
            data={"history": history},
            timestamp=datetime.utcnow().isoformat(),
        )
    
    except Exception as e:
        logger.error(f"Memory history error: {e}")
        raise HTTPException(status_code=500, detail=str(e))
