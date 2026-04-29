"""Omnix-only orchestration layer."""

from __future__ import annotations

import logging
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional

from app.agents import get_omnix_agent
from app.memory_system import get_memory_system
from app.state_manager import UserState, get_state_manager
from app.tools import get_tool_manager

logger = logging.getLogger(__name__)


class OrchestrationMode(Enum):
    """Execution modes retained for API compatibility."""

    SEQUENTIAL = "sequential"
    PARALLEL = "parallel"
    INTELLIGENT = "intelligent"
    REALTIME = "realtime"


class AgentOrchestrator:
    """Single-agent orchestrator backed by OmnixAgent."""

    def __init__(self):
        self.state_manager = get_state_manager()
        self.memory_system = get_memory_system()
        self.tool_manager = get_tool_manager()
        self.agent = get_omnix_agent()
        self.execution_history: List[Dict[str, Any]] = []
        logger.info("Omnix single-agent orchestrator initialized")

    async def orchestrate(
        self,
        user_request: str,
        user_id: int,
        mode: OrchestrationMode | str = OrchestrationMode.INTELLIGENT,
    ) -> Dict[str, Any]:
        """Run analysis + OmnixAgent response generation + state persistence."""

        mode_value = self._normalize_mode(mode)
        state = self.state_manager.get_user_state(user_id)
        analysis = await self._analyze_request(user_request, user_id)
        history = await self.memory_system.get_history(user_id, limit=10)

        agent_result = await self.agent.handle_conversation(
            user_id=user_id,
            message=user_request,
            conversation_history=history,
        )

        result = {
            "mode": mode_value,
            "analysis": analysis,
            "agent_result": agent_result,
            "timestamp": datetime.utcnow().isoformat(),
        }

        await self._update_state(result, state, user_id)
        self.execution_history.append(result)
        return result

    async def _analyze_request(self, request: str, user_id: int) -> Dict[str, Any]:
        """Lightweight intent and tool recommendation analysis."""

        recommended_tools = self._recommend_tools(request)
        intent = self._detect_intent(request)
        return {
            "user_id": user_id,
            "request": request,
            "intent": intent,
            "recommended_tools": recommended_tools,
            "tool_count": len(recommended_tools),
            "timestamp": datetime.utcnow().isoformat(),
        }

    def _detect_intent(self, request: str) -> str:
        text = request.lower()
        if any(k in text for k in ("repair", "fix", "broken", "not working")):
            return "service_assistance"
        if any(k in text for k in ("book", "appointment", "schedule", "reserve")):
            return "booking"
        if any(k in text for k in ("pay", "payment", "charge")):
            return "payment"
        if any(k in text for k in ("find", "search", "nearby", "where")):
            return "discovery"
        return "general_assistance"

    def _recommend_tools(self, request: str) -> List[str]:
        text = request.lower()
        tools: List[str] = []
        if any(k in text for k in ("find", "search", "nearby", "where", "repair", "shop")):
            tools.extend(["search_services", "get_location"])
        if any(k in text for k in ("book", "appointment", "schedule", "visit")):
            tools.append("book_service")
        if any(k in text for k in ("call", "phone", "contact")):
            tools.append("make_call")
        if any(k in text for k in ("message", "sms", "text", "notify")):
            tools.append("send_message")
        if any(k in text for k in ("pay", "payment", "charge")):
            tools.append("process_payment")
        if not tools:
            tools.append("web_search")

        seen = set()
        ordered = []
        for item in tools:
            if item not in seen:
                ordered.append(item)
                seen.add(item)
        return ordered

    def _normalize_mode(self, mode: OrchestrationMode | str) -> str:
        if isinstance(mode, OrchestrationMode):
            return mode.value
        text = str(mode).lower()
        if text in {m.value for m in OrchestrationMode}:
            return text
        return OrchestrationMode.INTELLIGENT.value

    async def _update_state(self, result: Dict[str, Any], state: UserState, user_id: int) -> None:
        state.last_action = result.get("analysis", {}).get("intent")
        state.last_execution = datetime.utcnow()
        self.state_manager.update_user_state(user_id, state)
        await self.memory_system.store(user_id, f"execution_{datetime.utcnow().timestamp()}", result)

    def get_status(self) -> Dict[str, Any]:
        return {
            "orchestrator_ready": True,
            "execution_count": len(self.execution_history),
            "timestamp": datetime.utcnow().isoformat(),
        }


class MultiAgentController:
    """Compatibility wrapper retained for existing imports."""

    def __init__(self):
        self.orchestrator = AgentOrchestrator()
        self.active_sessions: Dict[int, Dict[str, Any]] = {}

    async def handle_request(self, user_id: int, request: str, mode: str = "intelligent") -> Dict[str, Any]:
        return await self.orchestrator.orchestrate(request, user_id, mode)

    def get_status(self) -> Dict[str, Any]:
        return {
            "orchestrator_ready": True,
            "active_sessions": len(self.active_sessions),
            "timestamp": datetime.utcnow().isoformat(),
        }


_orchestrator: Optional[AgentOrchestrator] = None
_controller: Optional[MultiAgentController] = None


def get_orchestrator() -> AgentOrchestrator:
    global _orchestrator
    if _orchestrator is None:
        _orchestrator = AgentOrchestrator()
    return _orchestrator


def get_controller() -> MultiAgentController:
    global _controller
    if _controller is None:
        _controller = MultiAgentController()
    return _controller
