"""
God-Level Unified Orchestration System
Bringing all systems together: agents, memory, skills, extensions, tools

Architecture:
- OmnixAgent (core agent logic)
- AdvancedMemorySystem (intelligent memory)
- SkillSystem (knowledge injection)
- ExtensionManager (customization)
- ToolManager (real-time execution)
"""

import logging
import asyncio
from typing import Dict, List, Any, Optional
from datetime import datetime

from app.agent_core import OmnixAgent, get_agent, get_or_create_agent
from app.advanced_memory import get_advanced_memory_system
from app.skill_system import get_skill_registry, get_skill_loader, discover_skills_in_path
from app.extension_system import get_extension_manager, ExtensionHook, trigger_hook
from app.tools import get_tool_manager
from app.state_manager import get_state_manager

logger = logging.getLogger(__name__)


class GodLevelOmnixSystem:
    """
    God-level Omnix System
    
    Unified orchestration of all components:
    - Multi-agent coordination
    - Advanced memory with compression
    - Skill-based knowledge injection
    - Extensible plugin system
    - Real-time tool execution
    """
    
    def __init__(self):
        self.memory_system = get_advanced_memory_system()
        self.skill_registry = get_skill_registry()
        self.skill_loader = get_skill_loader()
        self.extension_manager = get_extension_manager()
        self.tool_manager = get_tool_manager()
        self.state_manager = get_state_manager()
        
        self.agents: Dict[int, OmnixAgent] = {}  # user_id -> main agent
        self.sessions: Dict[int, Dict] = {}      # user_id -> session data
        
        logger.info("✅ God-Level Omnix System initialized")
        logger.info(f"📊 Components: Memory, Skills, Extensions, Tools, Agents")
    
    async def initialize(self):
        """Initialize all systems"""
        logger.info("🚀 Initializing God-Level Omnix System...")
        
        # Discover skills
        try:
            self.skill_registry.add_discovery_path("./skills")
            self.skill_registry.discover_skills()
            logger.info(f"✅ Skills loaded: {len(self.skill_registry.skills)}")
        except Exception as e:
            logger.warning(f"⚠️ Skill discovery failed: {e}")
        
        # Discover plugins
        try:
            self.extension_manager.add_discovery_path("./extensions")
            logger.info("✅ Extension system ready")
        except Exception as e:
            logger.warning(f"⚠️ Extension discovery failed: {e}")
        
        logger.info("✅✅✅ All systems initialized")
    
    async def orchestrate(self, user_id: int, request: str, 
                         mode: str = "intelligent") -> Dict[str, Any]:
        """
        Main orchestration endpoint
        
        Coordinates:
        1. Agent retrieval/creation
        2. Memory context injection
        3. Skill discovery and injection
        4. Extension hook triggering
        5. Tool execution
        6. Result storage
        """
        
        logger.info(f"🎯 Orchestrating for user {user_id}: {request[:100]}...")
        
        # Create session
        session_id = f"session_{user_id}_{datetime.utcnow().timestamp()}"
        self.sessions[session_id] = {
            "user_id": user_id,
            "request": request,
            "started": datetime.utcnow(),
            "status": "running"
        }
        
        try:
            # Trigger hook: request start
            await trigger_hook(ExtensionHook.REQUEST_START, 
                              f"agent_0", user_id, {"request": request})
            
            # Get or create agent
            if user_id not in self.agents:
                agent = get_or_create_agent(user_id)
                await agent.initialize()
                self.agents[user_id] = agent
            else:
                agent = self.agents[user_id]
            
            # Get memory context
            memory_context = await self.memory_system.query(user_id, request)
            
            # Get relevant skills
            skills_context = self.skill_loader.get_skills_for_agent(user_id, request)
            
            # Inject context into request
            enhanced_request = request
            if memory_context:
                enhanced_request = f"{memory_context}\n\n{request}"
            if skills_context:
                enhanced_request = f"{enhanced_request}\n\n{skills_context}"
            
            # Orchestrate with agent
            result = await agent.orchestrate(enhanced_request, mode)
            
            # Store result in memory
            await self.memory_system.store(user_id, f"result_{session_id}", result)
            
            # Update session
            self.sessions[session_id]["status"] = "completed"
            self.sessions[session_id]["result"] = result
            self.sessions[session_id]["completed"] = datetime.utcnow()
            
            # Trigger hook: request end
            await trigger_hook(ExtensionHook.REQUEST_END,
                              f"agent_0", user_id, {"result": result})
            
            logger.info(f"✅ Orchestration complete for user {user_id}")
            
            return {
                "status": "success",
                "result": result,
                "session_id": session_id,
                "agent": agent.agent_name,
                "memory_injected": memory_context is not None,
                "skills_injected": bool(skills_context),
            }
        
        except Exception as e:
            logger.error(f"❌ Orchestration error: {e}")
            
            self.sessions[session_id]["status"] = "error"
            self.sessions[session_id]["error"] = str(e)
            
            await trigger_hook(ExtensionHook.REQUEST_END,
                              f"agent_0", user_id, {"error": str(e)})
            
            return {
                "status": "error",
                "error": str(e),
                "session_id": session_id,
            }
    
    async def create_subordinate_agent(self, user_id: int, parent_agent_id: int = 0) -> OmnixAgent:
        """Create subordinate agent for task delegation"""
        main_agent = self.agents.get(user_id)
        if not main_agent:
            main_agent = get_or_create_agent(user_id)
            await main_agent.initialize()
            self.agents[user_id] = main_agent
        
        subordinate = await main_agent.create_subordinate("subtask")
        return subordinate
    
    def get_user_state(self, user_id: int) -> Dict:
        """Get user state"""
        return self.state_manager.get_user_state(user_id).to_dict() if self.state_manager.get_user_state(user_id) else {}
    
    def get_memory_stats(self, user_id: int) -> Dict:
        """Get memory statistics for user"""
        return self.memory_system.get_stats(user_id)
    
    def get_agent_stats(self, user_id: int) -> Dict:
        """Get agent statistics"""
        agent = self.agents.get(user_id)
        if not agent:
            return {"error": "Agent not found"}
        return agent.get_stats()
    
    def get_system_health(self) -> Dict:
        """Get overall system health"""
        return {
            "status": "healthy",
            "agents_active": len(self.agents),
            "sessions_active": sum(1 for s in self.sessions.values() if s.get("status") == "running"),
            "extensions": self.extension_manager.get_stats(),
            "memory_tiers": "short/long/episodic/bulk",
            "tools_available": len(self.tool_manager.discover_tools()),
            "timestamp": datetime.utcnow().isoformat(),
        }
    
    async def search_memory(self, user_id: int, query: str) -> List[Dict]:
        """Search user's memory"""
        context = await self.memory_system.query(user_id, query, limit=10)
        history = await self.memory_system.get_history(user_id, limit=10)
        
        return {
            "query": query,
            "context": context,
            "history": history,
        }
    
    def search_skills(self, query: str, limit: int = 10) -> List[Dict]:
        """Search available skills"""
        skills = self.skill_registry.search_skills(query, limit)
        return [s.to_dict() for s in skills]
    
    def get_tools(self) -> List[Dict]:
        """Get available tools"""
        return self.tool_manager.discover_tools()
    
    async def intervene(self, user_id: int, message: str):
        """Send intervention message to agent"""
        agent = self.agents.get(user_id)
        if agent:
            agent.intervene(message)
            logger.info(f"🎯 Intervention sent to user {user_id}")


# Global system instance
_omnix_system: Optional[GodLevelOmnixSystem] = None


def get_omnix_system() -> GodLevelOmnixSystem:
    """Get or create God-level Omnix system"""
    global _omnix_system
    if _omnix_system is None:
        _omnix_system = GodLevelOmnixSystem()
    return _omnix_system


async def initialize_omnix_system():
    """Initialize the God-level system"""
    system = get_omnix_system()
    await system.initialize()
