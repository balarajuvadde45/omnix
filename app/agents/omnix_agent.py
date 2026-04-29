"""Realtime Omnix agent loop."""

from __future__ import annotations

import json
import logging
import re
from typing import Any, Dict, List, Optional

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI

from app.config import get_settings
from app.mcp_server import get_mcp_server
from app.tools import AVAILABLE_TOOLS, get_tool_manager, list_tools

load_dotenv()

logger = logging.getLogger(__name__)


class OmnixAgent:
    """Main realtime agent that plans with JSON and executes MCP tools."""

    def __init__(
        self,
        model_name: Optional[str] = None,
        temperature: float = 0.2,
        max_tokens: int = 2000,
        max_tool_iterations: int = 4,
    ):
        settings = get_settings()
        self.model_name = model_name or settings.MODEL_NAME
        self.temperature = temperature
        self.max_tokens = max_tokens
        self.max_tool_iterations = max_tool_iterations
        self.llm = ChatOpenAI(
            model_name=self.model_name,
            temperature=self.temperature,
            max_tokens=self.max_tokens,
        )
        self.tool_manager = get_tool_manager()
        self.mcp_server = get_mcp_server()
        self.tools = list(AVAILABLE_TOOLS.values())
        logger.info("Omnix Agent initialized with %s tools", len(self.tools))

    async def handle_conversation(
        self,
        user_id: int,
        message: str,
        conversation_history: Optional[List[Dict[str, str]]] = None,
    ) -> Dict[str, Any]:
        """Process a message through the realtime planning loop."""
        try:
            return await self.run_realtime_loop(
                user_id=user_id,
                message=message,
                conversation_history=conversation_history or [],
            )
        except Exception as exc:
            logger.exception("Error in Omnix realtime loop")
            fallback = self._fallback_response(message)
            return {
                "success": False,
                "response": fallback["response"],
                "tools_used": [],
                "tool_results": [],
                "next_steps": fallback["next_steps"],
                "error": str(exc),
            }

    async def process_request(
        self,
        message: str,
        conversation_history: Optional[List[Dict[str, str]]] = None,
        context: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Compatibility wrapper used by older tests/routes."""
        return await self.handle_conversation(
            user_id=(context or {}).get("user_id", 0),
            message=message,
            conversation_history=conversation_history or [],
        )

    async def run_realtime_loop(
        self,
        user_id: int,
        message: str,
        conversation_history: List[Dict[str, str]],
    ) -> Dict[str, Any]:
        """Ask the LLM for JSON decisions, execute tools, and return a response."""
        system_prompt = self._build_system_prompt(user_id, conversation_history)
        messages: List[Dict[str, str]] = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": message},
        ]
        tools_used: List[str] = []
        tool_results: List[Dict[str, Any]] = []
        decisions: List[Dict[str, Any]] = []

        for iteration in range(1, self.max_tool_iterations + 1):
            decision = await self._decide(messages, message, tool_results)
            decisions.append(decision)

            action = str(decision.get("action", "respond")).lower()
            tool_name = decision.get("tool_name")

            if action == "use_tool" and tool_name:
                tool_args = decision.get("tool_args") or {}
                result = await self.tool_manager.run_tool(
                    tool_name,
                    tool_args,
                    context={"user_id": user_id, "user_message": message},
                )
                tools_used.append(tool_name)
                tool_results.append(
                    {
                        "tool_name": tool_name,
                        "tool_args": tool_args,
                        "result": result,
                    }
                )

                messages.append({"role": "assistant", "content": json.dumps(decision, ensure_ascii=True)})
                messages.append(
                    {
                        "role": "user",
                        "content": (
                            f"Tool result for iteration {iteration}: "
                            f"{json.dumps(tool_results[-1], ensure_ascii=True)}\n"
                            "Continue the workflow. If enough work is done, respond to the user."
                        ),
                    }
                )
                continue

            return {
                "success": True,
                "response": str(decision.get("response") or ""),
                "tools_used": tools_used,
                "tool_results": tool_results,
                "next_steps": self._as_list(decision.get("next_steps")),
                "loop": {
                    "iterations": iteration,
                    "decisions": decisions,
                    "mode": "llm_json_tool_loop",
                },
            }

        final = await self._finalize_after_tools(messages, tool_results)
        return {
            "success": True,
            "response": final.get("response", "I completed the available tool workflow."),
            "tools_used": tools_used,
            "tool_results": tool_results,
            "next_steps": self._as_list(final.get("next_steps")),
            "loop": {
                "iterations": self.max_tool_iterations,
                "decisions": decisions,
                "mode": "llm_json_tool_loop",
            },
        }

    def _build_system_prompt(self, user_id: int, conversation_history: List[Dict[str, str]]) -> str:
        history = self._format_history(conversation_history)
        tools_prompt = self.mcp_server.build_tools_prompt()
        return f"""You are Omnix, a realtime agentic AI assistant.

You run this loop for every user message:
1. Understand the user request and context.
2. Decide whether to answer directly or use one MCP tool.
3. If using a tool, return strict JSON with action="use_tool".
4. After a tool result, decide the next tool or final response.
5. The user only sees the final response, not your private reasoning.

Important service-workflow policy:
- If the user only reports a problem, give troubleshooting suggestions and offer action options.
- Do not call, message, book, or pay a third party until the user confirms that action.
- If the user asks for nearby help and no explicit area is provided, use get_location before asking for location manually.
- If the user confirms a service option, search local services, call/message if contact details are available, then book only when the needed details are clear.
- If required information is missing, ask a concise follow-up instead of inventing it.

Return JSON only in this exact shape:
{{
  "thought": "short private reasoning",
  "action": "respond" or "use_tool",
  "tool_name": null or one exact MCP tool name,
  "tool_args": {{}},
  "response": "user-facing text when action is respond",
  "next_steps": ["optional user-facing next actions"]
}}

Current user_id: {user_id}

Conversation history:
{history}

{tools_prompt}
"""

    async def _decide(
        self,
        messages: List[Dict[str, str]],
        original_message: str,
        tool_results: List[Dict[str, Any]],
    ) -> Dict[str, Any]:
        try:
            response = await self.llm.ainvoke(messages)
            raw = str(response.content)
            parsed = self._parse_json(raw)
            if parsed:
                return self._enforce_required_tool_step(parsed, original_message, tool_results)
            return self._enforce_required_tool_step({
                "thought": "Model returned non-JSON text.",
                "action": "respond",
                "tool_name": None,
                "tool_args": {},
                "response": raw,
                "next_steps": [],
            }, original_message, tool_results)
        except Exception as exc:
            logger.warning("LLM decision failed, using deterministic fallback: %s", exc)
            return self._fallback_decision(original_message, tool_results)

    def _enforce_required_tool_step(
        self,
        decision: Dict[str, Any],
        message: str,
        tool_results: List[Dict[str, Any]],
    ) -> Dict[str, Any]:
        """Guard common service workflows when the model narrates a tool step."""
        text = message.lower()
        action = str(decision.get("action", "respond")).lower()
        used_tools = [item.get("tool_name") for item in tool_results]

        confirmed_nearby_service = (
            any(k in text for k in ("nearby", "near me", "connect me", "schedule", "technician", "repair"))
            and any(k in text for k in ("repair", "technician", "service", "visit"))
        )

        if confirmed_nearby_service and "get_location" not in used_tools and "search_services" not in used_tools:
            if action == "respond":
                return {
                    "thought": "Nearby service workflow needs location before service search.",
                    "action": "use_tool",
                    "tool_name": "get_location",
                    "tool_args": {},
                    "response": "",
                    "next_steps": [],
                }

        if "get_location" in used_tools and "search_services" not in used_tools:
            latest_location = next(
                (item.get("result", {}).get("result", {}) for item in reversed(tool_results) if item.get("tool_name") == "get_location"),
                {},
            )
            address = latest_location.get("address") or "current location"
            if confirmed_nearby_service and action == "respond":
                return {
                    "thought": "Location is known; continue to service search.",
                    "action": "use_tool",
                    "tool_name": "search_services",
                    "tool_args": {
                        "service_type": "TV repair",
                        "location": address,
                        "radius": 5000,
                    },
                    "response": "",
                    "next_steps": [],
                }

        return decision

    async def _finalize_after_tools(
        self,
        messages: List[Dict[str, str]],
        tool_results: List[Dict[str, Any]],
    ) -> Dict[str, Any]:
        messages.append(
            {
                "role": "user",
                "content": (
                    "Tool loop limit reached. Return final JSON with action='respond' "
                    f"using these results: {json.dumps(tool_results, ensure_ascii=True)}"
                ),
            }
        )
        decision = await self._decide(messages, "", tool_results)
        if decision.get("action") == "respond":
            return decision
        return {
            "response": "I made progress, but I need one more confirmation before continuing.",
            "next_steps": ["Confirm the next action you want me to take."],
        }

    def _parse_json(self, raw: str) -> Optional[Dict[str, Any]]:
        try:
            value = json.loads(raw)
            return value if isinstance(value, dict) else None
        except json.JSONDecodeError:
            pass

        match = re.search(r"\{.*\}", raw, re.DOTALL)
        if not match:
            return None
        try:
            value = json.loads(match.group(0))
            return value if isinstance(value, dict) else None
        except json.JSONDecodeError:
            return None

    def _fallback_decision(self, message: str, tool_results: List[Dict[str, Any]]) -> Dict[str, Any]:
        text = message.lower().strip()

        if tool_results:
            return {
                "thought": "Tool results are available; summarize them.",
                "action": "respond",
                "tool_name": None,
                "tool_args": {},
                "response": self._summarize_tool_results(tool_results),
                "next_steps": ["Confirm if you want me to continue with booking or messaging."],
            }

        if text in {"1", "option 1"} or any(k in text for k in ("connect", "schedule repair", "repair guy")):
            return {
                "thought": "User confirmed service assistance.",
                "action": "use_tool",
                "tool_name": "search_services",
                "tool_args": {
                    "service_type": "TV repair",
                    "location": "current location",
                    "radius": 5000,
                },
                "response": "",
                "next_steps": [],
            }

        fallback = self._fallback_response(message)
        return {
            "thought": "Answer directly and offer safe next actions.",
            "action": "respond",
            "tool_name": None,
            "tool_args": {},
            "response": fallback["response"],
            "next_steps": fallback["next_steps"],
        }

    def _fallback_response(self, message: str) -> Dict[str, Any]:
        text = message.lower()
        if any(k in text for k in ("tv", "television")) and any(k in text for k in ("not working", "problem", "issue")):
            return {
                "response": (
                    "Try these quick checks first: confirm the power cable is firmly connected, "
                    "test another socket, replace or recharge the remote batteries, check the input/source, "
                    "and restart the TV for 60 seconds. If it still fails, I can help arrange a repair visit."
                ),
                "next_steps": [
                    "Connect me to a nearby TV repair technician.",
                    "Walk me through troubleshooting step by step.",
                    "Help me check warranty or service-center options.",
                ],
            }

        return {
            "response": "I can help with that. Tell me whether you want advice, local service help, or a booking.",
            "next_steps": ["Get suggestions", "Find a nearby service", "Schedule an appointment"],
        }

    def _summarize_tool_results(self, tool_results: List[Dict[str, Any]]) -> str:
        latest = tool_results[-1]
        tool_name = latest.get("tool_name", "tool")
        result = latest.get("result", {})
        return f"I used {tool_name} and got this result: {json.dumps(result, ensure_ascii=True)}"

    def _format_history(self, conversation_history: List[Dict[str, str]]) -> str:
        if not conversation_history:
            return "No previous messages."
        lines = []
        for item in conversation_history[-8:]:
            role = item.get("role", "unknown")
            content = item.get("content", "")
            lines.append(f"{role}: {content}")
        return "\n".join(lines)

    def _as_list(self, value: Any) -> List[str]:
        if value is None:
            return []
        if isinstance(value, list):
            return [str(item) for item in value]
        return [str(value)]

    def get_available_tools(self) -> List[Dict[str, str]]:
        """Get list of available runtime tools."""
        return list_tools()


_omnix_agent: Optional[OmnixAgent] = None


def get_omnix_agent() -> OmnixAgent:
    """Get or create Omnix Agent instance."""
    global _omnix_agent
    if _omnix_agent is None:
        _omnix_agent = OmnixAgent()
    return _omnix_agent
