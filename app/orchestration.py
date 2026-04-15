"""
Agent Orchestration System - Central command for God-level capabilities

This is the heart of the system that orchestrates all agents, tools, memory, 
and capabilities to deliver superior user experiences.
"""

import logging
import asyncio
from typing import Dict, List, Any, Optional
from datetime import datetime
from enum import Enum
import json

from app.agents import (
    Agent,
    MemoryAgent,
    ToolAgent,
    DecisionAgent,
    get_agent,
)
from app.state_manager import get_state_manager, UserState
from app.tools import get_tool_manager, RealTimeToolManager
from app.memory_system import get_memory_system
from app.llm_integration import get_llm_client

logger = logging.getLogger(__name__)


class OrchestrationMode(Enum):
    """Orchestration modes"""
    SEQUENTIAL = "sequential"
    PARALLEL = "parallel"
    INTELLIGENT = "intelligent"
    REALTIME = "realtime"


class AgentOrchestrator:
    """Orchestrate multiple agents to achieve complex goals"""
    
    def __init__(self):
        self.state_manager = get_state_manager()
        self.tool_manager = get_tool_manager()
        self.memory_system = get_memory_system()
        self.llm_client = get_llm_client()
        
        self.agents: Dict[str, Agent] = {}
        self.execution_queue: List[Dict] = []
        self.execution_history: List[Dict] = []
        
        self._initialize_agents()
        logger.info("✅ Agent Orchestrator initialized")
    
    def _initialize_agents(self):
        """Initialize all agents"""
        self.agents = {
            "memory": get_agent("memory"),
            "tool": get_agent("tool"),
            "decision": get_agent("decision"),
        }
        logger.info(f"✅ Initialized {len(self.agents)} agents")
    
    async def orchestrate(
        self,
        user_request: str,
        user_id: int,
        mode: OrchestrationMode = OrchestrationMode.INTELLIGENT,
    ) -> Dict[str, Any]:
        """Main orchestration function"""
        
        logger.info(f"🎯 Starting orchestration for user {user_id}")
        
        # Get or create user state
        state = self.state_manager.get_user_state(user_id)
        
        # Analyze request
        analysis = await self._analyze_request(user_request, user_id)
        
        # Make decision
        plan = await self._make_decision(analysis, state)
        
        # Execute plan
        result = await self._execute_plan(plan, analysis, state, mode)
        
        # Update state and memory
        await self._update_state(result, state, user_id)
        
        return result
    
    async def _analyze_request(self, request: str, user_id: int) -> Dict[str, Any]:
        """Analyze user request"""
        
        logger.info(f"📊 Analyzing request: {request[:100]}...")
        
        # Use memory agent to understand context
        memory_agent = self.agents["memory"]
        context = await memory_agent.retrieve_context(request, user_id)
        
        # Use tool agent to identify tools
        tool_agent = self.agents["tool"]
        tools = await tool_agent.identify_tools(request)
        
        analysis = {
            "request": request,
            "context": context,
            "tools": tools,
            "timestamp": datetime.utcnow().isoformat(),
        }
        
        logger.info(f"✅ Request analyzed. Tools identified: {len(tools)}")
        return analysis
    
    async def _make_decision(self, analysis: Dict, state: UserState) -> Dict[str, Any]:
        """Make decision about what to do"""
        
        logger.info("🤔 Making decision...")
        
        decision_agent = self.agents["decision"]
        
        decision = await decision_agent.decide(
            analysis=analysis,
            user_state=state,
            available_tools=self.tool_manager.discover_tools(),
        )
        
        logger.info(f"✅ Decision made: {decision.get('action')}")
        return decision
    
    async def _execute_plan(
        self,
        plan: Dict[str, Any],
        analysis: Dict[str, Any],
        state: UserState,
        mode: OrchestrationMode,
    ) -> Dict[str, Any]:
        """Execute the plan"""
        
        logger.info(f"⚙️ Executing plan in {mode.value} mode")
        
        if mode == OrchestrationMode.SEQUENTIAL:
            return await self._execute_sequential(plan, analysis, state)
        elif mode == OrchestrationMode.PARALLEL:
            return await self._execute_parallel(plan, analysis, state)
        elif mode == OrchestrationMode.REALTIME:
            return await self._execute_realtime(plan, analysis, state)
        else:  # INTELLIGENT
            return await self._execute_intelligent(plan, analysis, state)
    
    async def _execute_sequential(
        self,
        plan: Dict[str, Any],
        analysis: Dict[str, Any],
        state: UserState,
    ) -> Dict[str, Any]:
        """Execute plan sequentially"""
        
        logger.info("Running plan sequentially...")
        
        steps = plan.get("steps", [])
        results = []
        
        for step in steps:
            logger.info(f"Executing step: {step.get('name')}")
            
            if step["type"] == "tool":
                result = await self.tool_manager.run_tool(
                    step.get("tool_name"),
                    step.get("params", {}),
                )
            else:
                result = {"status": "skipped"}
            
            results.append(result)
        
        return {
            "plan": plan,
            "results": results,
            "mode": "sequential",
            "timestamp": datetime.utcnow().isoformat(),
        }
    
    async def _execute_parallel(
        self,
        plan: Dict[str, Any],
        analysis: Dict[str, Any],
        state: UserState,
    ) -> Dict[str, Any]:
        """Execute plan with parallel tasks"""
        
        logger.info("Running plan with parallel execution...")
        
        steps = plan.get("steps", [])
        
        # Group parallelizable steps
        tasks = []
        
        for step in steps:
            if step.get("parallelizable", False):
                task = asyncio.create_task(
                    self.tool_manager.run_tool(
                        step.get("tool_name"),
                        step.get("params", {}),
                    )
                )
                tasks.append(task)
        
        # Execute parallel
        if tasks:
            results = await asyncio.gather(*tasks, return_exceptions=True)
        else:
            results = []
        
        return {
            "plan": plan,
            "results": results,
            "mode": "parallel",
            "timestamp": datetime.utcnow().isoformat(),
        }
    
    async def _execute_realtime(
        self,
        plan: Dict[str, Any],
        analysis: Dict[str, Any],
        state: UserState,
    ) -> Dict[str, Any]:
        """Execute plan in real-time"""
        
        logger.info("Running plan in real-time mode...")
        
        # This is for streaming/immediate responses
        steps = plan.get("steps", [])
        
        partial_results = []
        
        for step in steps:
            logger.info(f"Real-time executing: {step.get('name')}")
            
            result = await self.tool_manager.run_tool(
                step.get("tool_name"),
                step.get("params", {}),
            )
            
            partial_results.append(result)
            
            # Could stream results here
        
        return {
            "plan": plan,
            "results": partial_results,
            "mode": "realtime",
            "timestamp": datetime.utcnow().isoformat(),
        }
    
    async def _execute_intelligent(
        self,
        plan: Dict[str, Any],
        analysis: Dict[str, Any],
        state: UserState,
    ) -> Dict[str, Any]:
        """Execute plan intelligently - choose best method per step"""
        
        logger.info("Running plan with intelligent execution...")
        
        steps = plan.get("steps", [])
        results = []
        
        # Analyze which steps can be parallel
        parallel_groups = self._group_parallelizable_steps(steps)
        
        for group in parallel_groups:
            if len(group) > 1:
                # Execute parallel
                tasks = [
                    self.tool_manager.run_tool(step.get("tool_name"), step.get("params", {}))
                    for step in group
                ]
                group_results = await asyncio.gather(*tasks, return_exceptions=True)
                results.extend(group_results)
            else:
                # Execute sequential
                step = group[0]
                result = await self.tool_manager.run_tool(
                    step.get("tool_name"),
                    step.get("params", {}),
                )
                results.append(result)
        
        return {
            "plan": plan,
            "results": results,
            "mode": "intelligent",
            "timestamp": datetime.utcnow().isoformat(),
        }
    
    def _group_parallelizable_steps(self, steps: List[Dict]) -> List[List[Dict]]:
        """Group steps by parallelizability"""
        
        groups = []
        current_group = []
        
        for step in steps:
            if step.get("parallelizable", False):
                current_group.append(step)
            else:
                if current_group:
                    groups.append(current_group)
                    current_group = []
                groups.append([step])
        
        if current_group:
            groups.append(current_group)
        
        return groups
    
    async def _update_state(self, result: Dict, state: UserState, user_id: int) -> None:
        """Update state and memory"""
        
        # Store in memory
        await self.memory_system.store(
            user_id,
            f"execution_{datetime.utcnow().timestamp()}",
            result,
        )
        
        # Update user state
        state.last_action = result.get("plan", {}).get("action")
        state.last_execution = datetime.utcnow()
        
        self.state_manager.update_user_state(user_id, state)
        
        logger.info("✅ State updated")


class MultiAgentController:
    """Control multiple agent orchestrators"""
    
    def __init__(self):
        self.orchestrator = AgentOrchestrator()
        self.active_sessions: Dict[int, Dict] = {}
    
    async def handle_request(
        self,
        user_id: int,
        request: str,
        mode: str = "intelligent",
    ) -> Dict[str, Any]:
        """Handle user request"""
        
        logger.info(f"🚀 Handling request for user {user_id}")
        
        # Parse mode
        try:
            mode_enum = OrchestrationMode[mode.upper()]
        except KeyError:
            mode_enum = OrchestrationMode.INTELLIGENT
        
        # Orchestrate
        result = await self.orchestrator.orchestrate(request, user_id, mode_enum)
        
        return result
    
    def get_status(self) -> Dict[str, Any]:
        """Get system status"""
        return {
            "orchestrator_ready": True,
            "active_sessions": len(self.active_sessions),
            "timestamp": datetime.utcnow().isoformat(),
        }


# Global orchestrator instance
_orchestrator: Optional[AgentOrchestrator] = None
_controller: Optional[MultiAgentController] = None


def get_orchestrator() -> AgentOrchestrator:
    """Get or create orchestrator"""
    global _orchestrator
    if _orchestrator is None:
        _orchestrator = AgentOrchestrator()
    return _orchestrator


def get_controller() -> MultiAgentController:
    """Get or create controller"""
    global _controller
    if _controller is None:
        _controller = MultiAgentController()
    return _controller
