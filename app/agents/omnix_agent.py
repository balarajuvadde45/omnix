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
        resolved_message = self._resolve_short_option(message, conversation_history)
        user_prompt = self._build_user_prompt(message, resolved_message)
        messages: List[Dict[str, str]] = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ]
        tools_used: List[str] = []
        tool_results: List[Dict[str, Any]] = []
        decisions: List[Dict[str, Any]] = []

        for iteration in range(1, self.max_tool_iterations + 1):
            decision = await self._decide(messages, resolved_message, tool_results)
            decisions.append(decision)

            action = str(decision.get("action", "respond")).lower()
            tool_name = decision.get("tool_name")

            if action == "use_tool" and tool_name:
                tool_args = decision.get("tool_args") or {}
                result = await self.tool_manager.run_tool(
                    tool_name,
                    tool_args,
                    context={
                        "user_id": user_id,
                        "user_message": message,
                        "resolved_message": resolved_message,
                    },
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

            next_steps = self._normalize_next_steps(
                resolved_message,
                self._as_list(decision.get("next_steps")),
                tools_used,
            )
            return {
                "success": True,
                "response": str(decision.get("response") or ""),
                "tools_used": tools_used,
                "tool_results": tool_results,
                "next_steps": next_steps,
                "resolved_message": resolved_message,
                "loop": {
                    "iterations": iteration,
                    "decisions": decisions,
                    "mode": "llm_json_tool_loop",
                },
            }

        final = await self._finalize_after_tools(messages, tool_results)
        next_steps = self._normalize_next_steps(
            resolved_message,
            self._as_list(final.get("next_steps")),
            tools_used,
        )
        return {
            "success": True,
            "response": final.get("response", "I completed the available tool workflow."),
            "tools_used": tools_used,
            "tool_results": tool_results,
            "next_steps": next_steps,
            "resolved_message": resolved_message,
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
- For home repair/device problems, make the first user-facing next_step the local service scheduling option.
- Do not call, message, book, or pay a third party until the user confirms that action.
- If the user asks for nearby help and no explicit area is provided, use get_location before asking for location manually.
- If the user confirms a service option, search local services, call/message if contact details are available, then book only when the needed details are clear.
- If a user replies with a short option like "1", resolve it from the previous assistant options before deciding tools.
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
        confirmed_nearby_service = self._is_confirmed_nearby_service(text)
        wants_scheduling = self._wants_service_scheduling(text)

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
            latest_location = self._latest_tool_payload(tool_results, "get_location")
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

        if wants_scheduling and "search_services" in used_tools and "make_call" not in used_tools:
            provider = self._best_service_provider(tool_results)
            phone = provider.get("phone")
            if phone and action == "respond":
                return {
                    "thought": "User requested scheduling; call the provider to ask availability.",
                    "action": "use_tool",
                    "tool_name": "make_call",
                    "tool_args": {
                        "phone_number": phone,
                        "message": (
                            "Hi, I am calling for a user whose TV is not working. "
                            "Are you available for a repair visit, and what is your earliest available time?"
                        ),
                    },
                    "response": "",
                    "next_steps": [],
                }

        if wants_scheduling and "make_call" in used_tools and "book_service" not in used_tools:
            provider = self._best_service_provider(tool_results)
            call_result = self._latest_tool_payload(tool_results, "make_call")
            slot = call_result.get("recommended_slot") or {}
            if provider and slot.get("date") and slot.get("time") and action == "respond":
                return {
                    "thought": "Provider availability is known; book the requested repair visit.",
                    "action": "use_tool",
                    "tool_name": "book_service",
                    "tool_args": {
                        "service_name": provider.get("name") or "TV repair service",
                        "phone": provider.get("phone") or call_result.get("phone"),
                        "date": slot["date"],
                        "time": slot["time"],
                        "details": {
                            "issue": "TV is not working properly",
                            "source": "Omnix realtime service workflow",
                        },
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

        if self._is_confirmed_nearby_service(text):
            return {
                "thought": "User confirmed service assistance; get location first.",
                "action": "use_tool",
                "tool_name": "get_location",
                "tool_args": {},
                "response": "",
                "next_steps": [],
            }

        if text in {"1", "option 1"} or any(k in text for k in ("connect", "schedule repair", "repair guy")):
            return {
                "thought": "User confirmed service assistance.",
                "action": "use_tool",
                "tool_name": "get_location",
                "tool_args": {},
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
                    "Connect me to a nearby TV repair technician and schedule a visit.",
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
        payload = latest.get("result", {}).get("result", latest.get("result", {}))

        if tool_name == "book_service" and payload.get("success"):
            service = payload.get("service", "the service provider")
            date = payload.get("scheduled_date")
            time = payload.get("scheduled_time")
            confirmation = payload.get("confirmation_number")
            return (
                f"I scheduled {service} for {date} at {time}. "
                f"Confirmation number: {confirmation}."
            )

        if tool_name == "make_call" and payload.get("success"):
            slot = payload.get("recommended_slot") or {}
            if slot:
                return (
                    "I called the provider and they have availability "
                    f"on {slot.get('date')} at {slot.get('time')}. "
                    "I can book that slot if you want."
                )
            return "I called the provider and started the connection."

        if tool_name == "search_services":
            provider = self._best_service_provider(tool_results)
            if provider:
                return (
                    f"I found {provider.get('name')} near you, rated {provider.get('rating', 'N/A')}, "
                    f"about {provider.get('distance', 'nearby')}. Phone: {provider.get('phone', 'not listed')}."
                )

        if tool_name == "get_location" and payload.get("address"):
            return f"I found your current area as {payload['address']} and can search nearby services now."

        return f"I used {tool_name} and got this result: {json.dumps(payload, ensure_ascii=True)}"

    def _format_history(self, conversation_history: List[Dict[str, str]]) -> str:
        if not conversation_history:
            return "No previous messages."
        lines = []
        for item in conversation_history[-8:]:
            role = item.get("role", "unknown")
            content = item.get("content", "")
            meta = item.get("meta") if isinstance(item.get("meta"), dict) else {}
            next_steps = self._as_list(item.get("next_steps") or meta.get("next_steps"))
            if next_steps:
                content = f"{content}\nOptions: " + " | ".join(
                    f"{idx + 1}. {step}" for idx, step in enumerate(next_steps)
                )
            lines.append(f"{role}: {content}")
        return "\n".join(lines)

    def _build_user_prompt(self, message: str, resolved_message: str) -> str:
        if resolved_message == message:
            return message
        return (
            f"Original user message: {message}\n"
            f"Resolved intent from conversation history: {resolved_message}\n"
            "Act on the resolved intent while respecting confirmation and safety rules."
        )

    def _resolve_short_option(self, message: str, conversation_history: List[Dict[str, Any]]) -> str:
        text = message.strip().lower()
        if not self._is_short_confirmation(text):
            return message

        options = self._extract_recent_options(conversation_history)
        option_index = self._selected_option_index(text)

        if option_index is not None and 0 <= option_index < len(options):
            return f"The user selected option {option_index + 1}: {options[option_index]}"

        if options and text in {"yes", "y", "yeah", "yep", "ok", "okay", "sure", "go ahead", "do it"}:
            return f"The user confirmed the previous suggested action: {options[0]}"

        return message

    def _is_short_confirmation(self, text: str) -> bool:
        return text in {
            "1",
            "2",
            "3",
            "option 1",
            "option 2",
            "option 3",
            "first",
            "second",
            "third",
            "yes",
            "y",
            "yeah",
            "yep",
            "ok",
            "okay",
            "sure",
            "go ahead",
            "do it",
        }

    def _selected_option_index(self, text: str) -> Optional[int]:
        mapping = {
            "1": 0,
            "option 1": 0,
            "first": 0,
            "2": 1,
            "option 2": 1,
            "second": 1,
            "3": 2,
            "option 3": 2,
            "third": 2,
        }
        return mapping.get(text)

    def _extract_recent_options(self, conversation_history: List[Dict[str, Any]]) -> List[str]:
        for item in reversed(conversation_history[-8:]):
            options = self._options_from_history_item(item)
            if options:
                return options
        return []

    def _options_from_history_item(self, item: Dict[str, Any]) -> List[str]:
        candidates: List[str] = []

        for key in ("next_steps", "options"):
            candidates.extend(self._as_list(item.get(key)))

        for meta_key in ("meta", "metadata"):
            meta = item.get(meta_key)
            if isinstance(meta, dict):
                candidates.extend(self._as_list(meta.get("next_steps") or meta.get("options")))

        content = item.get("content") or item.get("summary") or ""
        parsed_content = self._parse_embedded_json(content)
        if parsed_content:
            candidates.extend(self._as_list(parsed_content.get("next_steps") or parsed_content.get("options")))
            content = str(parsed_content.get("content") or parsed_content.get("response") or content)

        candidates.extend(self._parse_numbered_options(str(content)))
        return [candidate.strip() for candidate in candidates if candidate and candidate.strip()]

    def _parse_embedded_json(self, content: Any) -> Optional[Dict[str, Any]]:
        if isinstance(content, dict):
            return content
        if not isinstance(content, str):
            return None
        try:
            parsed = json.loads(content)
            return parsed if isinstance(parsed, dict) else None
        except json.JSONDecodeError:
            return None

    def _parse_numbered_options(self, content: str) -> List[str]:
        options: List[str] = []
        for line in content.splitlines():
            match = re.match(r"^\s*(?:option\s*)?([1-3])[\).:-]\s+(.+)$", line, re.IGNORECASE)
            if match:
                options.append(match.group(2).strip())
        return options

    def _is_confirmed_nearby_service(self, text: str) -> bool:
        return (
            any(k in text for k in ("nearby", "near me", "connect me", "schedule", "technician", "repair", "selected option"))
            and any(k in text for k in ("repair", "technician", "service", "visit"))
        )

    def _wants_service_scheduling(self, text: str) -> bool:
        return self._is_confirmed_nearby_service(text) and any(
            k in text for k in ("schedule", "book", "appointment", "visit", "connect me")
        )

    def _latest_tool_payload(self, tool_results: List[Dict[str, Any]], tool_name: str) -> Dict[str, Any]:
        for item in reversed(tool_results):
            if item.get("tool_name") == tool_name:
                result = item.get("result", {})
                if isinstance(result, dict):
                    payload = result.get("result", result)
                    return payload if isinstance(payload, dict) else {}
        return {}

    def _best_service_provider(self, tool_results: List[Dict[str, Any]]) -> Dict[str, Any]:
        search_payload = self._latest_tool_payload(tool_results, "search_services")
        results = search_payload.get("results") if isinstance(search_payload, dict) else None
        if isinstance(results, list) and results:
            first = results[0]
            return first if isinstance(first, dict) else {}
        return {}

    def _as_list(self, value: Any) -> List[str]:
        if value is None:
            return []
        if isinstance(value, list):
            return [str(item) for item in value]
        return [str(value)]

    def _normalize_next_steps(self, message: str, next_steps: List[str], tools_used: List[str]) -> List[str]:
        """Keep short option replies aligned with the service workflow UX."""
        if tools_used or not self._is_device_problem_report(message):
            return self._dedupe_steps(next_steps)

        preferred = [
            "Connect me to a nearby TV repair technician and schedule a visit.",
            "Walk me through troubleshooting step by step.",
            "Help me check warranty or service-center options.",
        ]
        service_keywords = ("repair", "technician", "service", "schedule", "nearby")
        filtered = [
            step for step in next_steps
            if not any(keyword in step.lower() for keyword in service_keywords)
        ]
        return self._dedupe_steps(preferred + filtered)[:4]

    def _dedupe_steps(self, steps: List[str]) -> List[str]:
        seen = set()
        deduped: List[str] = []
        for step in steps:
            normalized = step.strip()
            key = normalized.lower()
            if normalized and key not in seen:
                deduped.append(normalized)
                seen.add(key)
        return deduped

    def _is_device_problem_report(self, message: str) -> bool:
        text = message.lower()
        return any(k in text for k in ("tv", "television")) and any(
            k in text for k in ("not working", "problem", "issue", "broken", "fix")
        )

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
