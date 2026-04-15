"""
God-Level API Routes
Using the unified GodLevelOmnixSystem

All endpoints expose god-level capabilities:
- Intelligent orchestration
- Advanced memory querying
- Skill injection
- Real-time tool execution
- Extension triggering
- Multi-agent coordination
"""

import logging
from fastapi import APIRouter, HTTPException, Query, Body, BackgroundTasks
from pydantic import BaseModel, Field
from typing import Dict, Any, List, Optional
from datetime import datetime

from app.god_level_omnix import get_omnix_system, initialize_omnix_system

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1", tags=["omnix"])


# Request/Response Models
class OrchestrateRequest(BaseModel):
    """Orchestration request"""
    user_id: int
    request: str
    mode: str = "intelligent"
    context: Dict[str, Any] = Field(default_factory=dict)


class MemoryQueryRequest(BaseModel):
    """Memory query request"""
    user_id: int
    query: str


class ToolExecutionRequest(BaseModel):
    """Tool execution request"""
    tool_name: str
    params: Dict[str, Any] = Field(default_factory=dict)


class InterventionRequest(BaseModel):
    """Human intervention request"""
    user_id: int
    message: str


class ApiResponse(BaseModel):
    """Standard API response"""
    success: bool
    data: Dict[str, Any] = Field(default_factory=dict)
    error: Optional[str] = None
    timestamp: str = Field(default_factory=lambda: datetime.utcnow().isoformat())


# Main Orchestration
@router.post("/orchestrate", response_model=ApiResponse)
async def orchestrate(request: OrchestrateRequest) -> Dict[str, Any]:
    """
    Main orchestration endpoint - God-level agent coordination
    
    Features:
    - Memory context injection
    - Skill discovery and loading
    - Extension hook triggering
    - Multi-agent coordination
    - Real-time tool execution
    """
    try:
        omnix = get_omnix_system()
        
        result = await omnix.orchestrate(
            user_id=request.user_id,
            request=request.request,
            mode=request.mode
        )
        
        return ApiResponse(
            success=True,
            data=result
        )
    
    except Exception as e:
        logger.error(f"Orchestration error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# Memory Management
@router.post("/memory/query", response_model=ApiResponse)
async def query_memory(request: MemoryQueryRequest) -> Dict[str, Any]:
    """
    Query user's memory
    
    Returns:
    - Context from short-term memory
    - Historical information
    - Relevant episodic memories
    """
    try:
        omnix = get_omnix_system()
        
        result = await omnix.search_memory(request.user_id, request.query)
        
        return ApiResponse(
            success=True,
            data=result
        )
    
    except Exception as e:
        logger.error(f"Memory query error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/memory/stats/{user_id}", response_model=ApiResponse)
async def get_memory_stats(user_id: int) -> Dict[str, Any]:
    """Get memory statistics and health"""
    try:
        omnix = get_omnix_system()
        
        stats = omnix.get_memory_stats(user_id)
        
        return ApiResponse(
            success=True,
            data=stats
        )
    
    except Exception as e:
        logger.error(f"Memory stats error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/memory/history/{user_id}", response_model=ApiResponse)
async def get_memory_history(user_id: int, limit: int = 20) -> Dict[str, Any]:
    """Get user's memory history"""
    try:
        omnix = get_omnix_system()
        memory_system = omnix.memory_system
        
        history = await memory_system.get_history(user_id, limit)
        
        return ApiResponse(
            success=True,
            data={"history": history, "count": len(history)}
        )
    
    except Exception as e:
        logger.error(f"Memory history error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# Skills Management
@router.get("/skills/search", response_model=ApiResponse)
async def search_skills(q: str = Query(...), limit: int = 10) -> Dict[str, Any]:
    """Search available skills"""
    try:
        omnix = get_omnix_system()
        
        skills = omnix.search_skills(q, limit)
        
        return ApiResponse(
            success=True,
            data={
                "query": q,
                "skills": skills,
                "count": len(skills)
            }
        )
    
    except Exception as e:
        logger.error(f"Skill search error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/skills/discover", response_model=ApiResponse)
async def discover_skills() -> Dict[str, Any]:
    """Discover and list all skills"""
    try:
        omnix = get_omnix_system()
        registry = omnix.skill_registry
        
        all_skills = list(registry.skills.values())
        
        return ApiResponse(
            success=True,
            data={
                "skills": [s.to_dict() for s in all_skills],
                "count": len(all_skills),
                "discovery_paths": len(registry.discovery_paths)
            }
        )
    
    except Exception as e:
        logger.error(f"Skill discovery error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# Tools Management
@router.get("/tools/discover", response_model=ApiResponse)
async def discover_tools() -> Dict[str, Any]:
    """Discover available tools"""
    try:
        omnix = get_omnix_system()
        
        tools = omnix.get_tools()
        
        return ApiResponse(
            success=True,
            data={
                "tools": tools,
                "count": len(tools)
            }
        )
    
    except Exception as e:
        logger.error(f"Tool discovery error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/tools/execute", response_model=ApiResponse)
async def execute_tool(request: ToolExecutionRequest) -> Dict[str, Any]:
    """Execute a specific tool"""
    try:
        omnix = get_omnix_system()
        tool_manager = omnix.tool_manager
        
        result = await tool_manager.run_tool(request.tool_name, request.params)
        
        return ApiResponse(
            success=True,
            data=result
        )
    
    except Exception as e:
        logger.error(f"Tool execution error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# Agent Management
@router.get("/agents/state/{user_id}", response_model=ApiResponse)
async def get_agent_state(user_id: int) -> Dict[str, Any]:
    """Get agent state and statistics"""
    try:
        omnix = get_omnix_system()
        
        agent_stats = omnix.get_agent_stats(user_id)
        user_state = omnix.get_user_state(user_id)
        
        return ApiResponse(
            success=True,
            data={
                "agent_stats": agent_stats,
                "user_state": user_state
            }
        )
    
    except Exception as e:
        logger.error(f"Agent state error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/agents/intervene", response_model=ApiResponse)
async def intervene(request: InterventionRequest) -> Dict[str, Any]:
    """Send intervention message to agent"""
    try:
        omnix = get_omnix_system()
        
        await omnix.intervene(request.user_id, request.message)
        
        return ApiResponse(
            success=True,
            data={"message": "Intervention queued"}
        )
    
    except Exception as e:
        logger.error(f"Intervention error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# System Management
@router.get("/health", response_model=ApiResponse)
async def health_check() -> Dict[str, Any]:
    """System health check"""
    try:
        omnix = get_omnix_system()
        
        health = omnix.get_system_health()
        
        return ApiResponse(
            success=True,
            data=health
        )
    
    except Exception as e:
        logger.error(f"Health check error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/extensions", response_model=ApiResponse)
async def get_extensions() -> Dict[str, Any]:
    """Get extension system status"""
    try:
        omnix = get_omnix_system()
        ext_manager = omnix.extension_manager
        
        return ApiResponse(
            success=True,
            data={
                "stats": ext_manager.get_stats(),
                "extensions": list(ext_manager.extensions.keys()),
                "hooks_available": [h.value for h in ext_manager.hook_handlers.keys()]
            }
        )
    
    except Exception as e:
        logger.error(f"Extension fetch error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/system/info", response_model=ApiResponse)
async def system_info() -> Dict[str, Any]:
    """Get complete system information"""
    try:
        omnix = get_omnix_system()
        
        return ApiResponse(
            success=True,
            data={
                "system_name": "Omnix God-Level Agent Platform",
                "version": "2.0.0",
                "description": "Multi-agent orchestration with advanced memory, skills, and extensions",
                "components": {
                    "agent_core": "God-level agent loop with dirty JSON parsing",
                    "memory": "Three-tier with intelligent compression",
                    "skills": "SKILL.md standard implementation",
                    "extensions": "Customization hook system",
                    "tools": "Real-time MCP tool execution",
                    "orchestration": "Unified coordination system"
                },
                "health": omnix.get_system_health()
            }
        )
    
    except Exception as e:
        logger.error(f"System info error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# Initialization
@router.on_event("startup")
async def startup():
    """Initialize systems on startup"""
    logger.info("🚀 Initializing God-Level Omnix System...")
    try:
        await initialize_omnix_system()
        logger.info("✅ Omnix System ready!")
    except Exception as e:
        logger.error(f"Initialization error: {e}")
