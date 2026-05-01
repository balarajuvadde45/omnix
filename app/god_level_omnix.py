"""God-level Omnix orchestration facade (OmnixAgent-only)."""

from __future__ import annotations

import logging
import json
from datetime import datetime
from typing import Any, Dict, List, Optional

from app.advanced_memory import get_advanced_memory_system
from app.agents.omnix_agent import OmnixAgent, get_omnix_agent
from app.extension_system import ExtensionHook, get_extension_manager, trigger_hook
from app.skill_system import get_skill_loader, get_skill_registry
from app.state_manager import get_state_manager
from app.tools import get_tool_manager

logger = logging.getLogger(__name__)


class GodLevelOmnixSystem:
    """Unified system wrapper around OmnixAgent + memory + tools."""

    def __init__(self):
        self.memory_system = get_advanced_memory_system()
        self.skill_registry = get_skill_registry()
        self.skill_loader = get_skill_loader()
        self.extension_manager = get_extension_manager()
        self.tool_manager = get_tool_manager()
        self.state_manager = get_state_manager()

        self.agent: OmnixAgent = get_omnix_agent()
        self.agent_runs: Dict[int, int] = {}
        self.sessions: Dict[str, Dict[str, Any]] = {}

        logger.info("God-level Omnix system initialized (single-agent mode)")

    async def initialize(self):
        """Initialize skills and extensions."""
        logger.info("Initializing Omnix system...")

        try:
            self.skill_registry.add_discovery_path("./skills")
            self.skill_registry.discover_skills()
            logger.info("Skills loaded: %s", len(self.skill_registry.skills))
        except Exception as exc:
            logger.warning("Skill discovery failed: %s", exc)

        try:
            self.extension_manager.add_discovery_path("./extensions")
            logger.info("Extension system ready")
        except Exception as exc:
            logger.warning("Extension discovery failed: %s", exc)

    async def orchestrate(self, user_id: int, request: str, mode: str = "intelligent") -> Dict[str, Any]:
        """Main orchestration endpoint."""
        logger.info("Orchestrating request for user %s", user_id)

        session_id = f"session_{user_id}_{datetime.utcnow().timestamp()}"
        self.sessions[session_id] = {
            "user_id": user_id,
            "request": request,
            "mode": mode,
            "status": "running",
            "started": datetime.utcnow(),
        }

        try:
            await trigger_hook(ExtensionHook.REQUEST_START, "omnix-agent", user_id, {"request": request})

            memory_context = await self.memory_system.query(user_id, request)
            raw_history = await self.memory_system.get_history(user_id, limit=20)
            conversation_history = self._coerce_conversation_history(raw_history)
            skills_context = self.skill_loader.get_skills_for_agent(user_id, request)

            if memory_context:
                conversation_history.append({"role": "system", "content": memory_context})
            if skills_context:
                conversation_history.append({"role": "system", "content": skills_context})

            result = await self.agent.handle_conversation(
                user_id=user_id,
                message=request,
                conversation_history=conversation_history,
            )

            await self._store_conversation_turn(user_id, session_id, request, result)
            await self.memory_system.store(user_id, f"result_{session_id}", result)
            self.agent_runs[user_id] = self.agent_runs.get(user_id, 0) + 1

            self.sessions[session_id]["status"] = "completed"
            self.sessions[session_id]["completed"] = datetime.utcnow()
            self.sessions[session_id]["result"] = result

            await trigger_hook(ExtensionHook.REQUEST_END, "omnix-agent", user_id, {"result": result})

            return {
                "status": "success",
                "session_id": session_id,
                "agent": "OmnixAgent",
                "result": result,
                "memory_injected": memory_context is not None,
                "skills_injected": bool(skills_context),
            }
        except Exception as exc:
            self.sessions[session_id]["status"] = "error"
            self.sessions[session_id]["error"] = str(exc)
            await trigger_hook(ExtensionHook.REQUEST_END, "omnix-agent", user_id, {"error": str(exc)})
            logger.exception("Orchestration error")
            return {
                "status": "error",
                "session_id": session_id,
                "error": str(exc),
            }

    async def create_subordinate_agent(self, user_id: int, parent_agent_id: int = 0) -> OmnixAgent:
        """Compatibility method retained for older integrations."""
        _ = (user_id, parent_agent_id)
        return self.agent

    def get_user_state(self, user_id: int) -> Dict[str, Any]:
        return self.state_manager.get_user_state(user_id).to_dict()

    def get_memory_stats(self, user_id: int) -> Dict[str, Any]:
        return self.memory_system.get_stats(user_id)

    def get_agent_stats(self, user_id: int) -> Dict[str, Any]:
        return {
            "agent_name": "OmnixAgent",
            "runs_for_user": self.agent_runs.get(user_id, 0),
            "sessions_for_user": len([s for s in self.sessions.values() if s.get("user_id") == user_id]),
        }

    def get_system_health(self) -> Dict[str, Any]:
        return {
            "status": "healthy",
            "agents_active": 1,
            "sessions_active": len([s for s in self.sessions.values() if s.get("status") == "running"]),
            "extensions": self.extension_manager.get_stats(),
            "memory_tiers": "short/long/episodic/bulk",
            "tools_available": len(self.tool_manager.discover_tools()),
            "timestamp": datetime.utcnow().isoformat(),
        }

    async def search_memory(self, user_id: int, query: str) -> Dict[str, Any]:
        context = await self.memory_system.query(user_id, query, limit=10)
        history = await self.memory_system.get_history(user_id, limit=10)
        return {
            "query": query,
            "context": context,
            "history": history,
        }

    def search_skills(self, query: str, limit: int = 10) -> List[Dict[str, Any]]:
        skills = self.skill_registry.search_skills(query, limit)
        return [skill.to_dict() for skill in skills]

    def get_tools(self) -> List[Dict[str, Any]]:
        return self.tool_manager.discover_tools()

    async def intervene(self, user_id: int, message: str):
        state = self.state_manager.get_user_state(user_id)
        state.context["latest_intervention"] = message
        self.state_manager.update_user_state(user_id, state)

    def _coerce_conversation_history(self, raw_history: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Convert memory records into role/content messages for the agent prompt."""
        history: List[Dict[str, Any]] = []
        for item in reversed(raw_history):
            role = item.get("role")
            content = item.get("content")

            if not role and isinstance(content, str):
                try:
                    parsed = json.loads(content)
                    if isinstance(parsed, dict):
                        role = parsed.get("role")
                        content = parsed.get("content") or parsed.get("response")
                        item = {**item, **parsed}
                except json.JSONDecodeError:
                    pass

            if role not in {"user", "assistant", "system"} or not content:
                continue

            entry: Dict[str, Any] = {
                "role": role,
                "content": str(content),
            }
            if item.get("next_steps"):
                entry["next_steps"] = item["next_steps"]
            if item.get("tools_used"):
                entry["tools_used"] = item["tools_used"]
            history.append(entry)

        return history[-10:]

    async def _store_conversation_turn(
        self,
        user_id: int,
        session_id: str,
        request: str,
        result: Dict[str, Any],
    ) -> None:
        await self.memory_system.store(
            user_id,
            f"conversation_{session_id}_user",
            {
                "type": "conversation_turn",
                "role": "user",
                "content": request,
            },
        )
        await self.memory_system.store(
            user_id,
            f"conversation_{session_id}_assistant",
            {
                "type": "conversation_turn",
                "role": "assistant",
                "content": result.get("response", ""),
                "next_steps": result.get("next_steps", []),
                "tools_used": result.get("tools_used", []),
            },
        )


_omnix_system: Optional[GodLevelOmnixSystem] = None


def get_omnix_system() -> GodLevelOmnixSystem:
    global _omnix_system
    if _omnix_system is None:
        _omnix_system = GodLevelOmnixSystem()
    return _omnix_system


async def initialize_omnix_system():
    system = get_omnix_system()
    await system.initialize()
