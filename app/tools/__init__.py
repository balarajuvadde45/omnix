"""
Tools package - Import all tools here
"""

import inspect
from datetime import datetime
from typing import List, Optional, Dict, Any
from app.tools.base_tool import BaseTool
from app.tools.search_tool import SearchTool
from app.tools.call_tool import CallTool
from app.tools.message_tool import SendMessageTool
from app.tools.booking_tool import BookingTool
from app.tools.location_tool import LocationTool
from app.tools.payment_tool import PaymentTool
from app.tools.food_tool import OrderFoodTool
from app.tools.web_search_tool import WebSearchTool

# Initialize all tools
AVAILABLE_TOOLS = {
    "search_services": SearchTool(),
    "make_call": CallTool(),
    "send_message": SendMessageTool(),
    "book_service": BookingTool(),
    "get_location": LocationTool(),
    "process_payment": PaymentTool(),
    "order_food": OrderFoodTool(),
    "web_search": WebSearchTool(),
}


def get_tool(tool_name: str) -> Optional[BaseTool]:
    """Get a tool by name"""
    return AVAILABLE_TOOLS.get(tool_name)


def list_tools() -> List[Dict[str, str]]:
    """List all available tools"""
    return [
        {
            "name": tool.name,
            "description": tool.description
        }
        for tool in AVAILABLE_TOOLS.values()
    ]


class ToolManager:
    """Minimal async tool manager compatibility layer."""

    def discover_tools(self) -> List[Dict[str, Any]]:
        try:
            from app.mcp_server import get_mcp_server

            return get_mcp_server().discover_tools()
        except Exception:
            return list_tools()

    async def run_tool(
        self,
        tool_name: str,
        params: Optional[Dict[str, Any]] = None,
        context: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        tool = get_tool(tool_name)
        if tool is None:
            builtin = await self._run_builtin_tool(tool_name, params or {})
            if builtin is not None:
                return {"status": "success", "tool": tool_name, "result": builtin}
            return {"status": "error", "error": f"Tool not found: {tool_name}"}

        params = self._normalize_params(tool_name, params or {}, context or {})
        accepted_params, missing = self._prepare_params(tool, params)
        if missing:
            return {
                "status": "needs_input",
                "tool": tool_name,
                "missing_args": missing,
                "message": f"Missing required arguments for {tool_name}: {', '.join(missing)}",
            }

        result = await tool.execute(**accepted_params)
        return {"status": "success", "tool": tool_name, "result": result}

    async def run_tool_chain(self, steps: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        results: List[Dict[str, Any]] = []
        for step in steps:
            tool_name = step.get("tool_name")
            params = step.get("params", {})
            results.append(await self.run_tool(tool_name, params))
        return results

    def _normalize_params(
        self,
        tool_name: str,
        params: Dict[str, Any],
        context: Dict[str, Any],
    ) -> Dict[str, Any]:
        normalized = dict(params)

        if tool_name == "get_location" and "user_id" not in normalized:
            normalized["user_id"] = context.get("user_id", 0)

        if tool_name == "send_message":
            if "type" in normalized and "message_type" not in normalized:
                normalized["message_type"] = normalized.pop("type")

        if tool_name == "make_call":
            if "phone" in normalized and "phone_number" not in normalized:
                normalized["phone_number"] = normalized.pop("phone")

        if tool_name == "book_service":
            for alias in ("phone_number", "service_phone", "contact_phone"):
                if alias in normalized and "phone" not in normalized:
                    normalized["phone"] = normalized.pop(alias)
                    break

        return normalized

    def _prepare_params(self, tool: BaseTool, params: Dict[str, Any]) -> tuple[Dict[str, Any], List[str]]:
        signature = inspect.signature(tool.execute)
        accepted: Dict[str, Any] = {}
        missing: List[str] = []

        for name, parameter in signature.parameters.items():
            if parameter.kind in (inspect.Parameter.VAR_POSITIONAL, inspect.Parameter.VAR_KEYWORD):
                continue
            if name in params:
                accepted[name] = params[name]
            elif parameter.default is inspect.Parameter.empty:
                missing.append(name)

        return accepted, missing

    async def _run_builtin_tool(self, tool_name: str, params: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        if tool_name == "analyze_data":
            return {
                "success": True,
                "analysis_type": params.get("analysis_type", "summary"),
                "summary": "Analysis completed.",
                "insights": [],
            }
        if tool_name == "manage_calendar":
            return {
                "success": True,
                "action": params.get("action", "create"),
                "event_id": "EVT123456",
                "timestamp": datetime.utcnow().isoformat(),
            }
        if tool_name == "send_email_ai":
            return {
                "success": True,
                "email_id": "EMAIL123456",
                "recipient": params.get("recipient"),
                "subject": params.get("subject"),
                "status": "sent",
            }
        if tool_name == "execute_code":
            return {
                "success": False,
                "error": "Code execution is disabled in the main service runtime.",
            }
        return None


RealTimeToolManager = ToolManager
_tool_manager: Optional[ToolManager] = None


def get_tool_manager() -> ToolManager:
    """Get or create shared tool manager."""
    global _tool_manager
    if _tool_manager is None:
        _tool_manager = ToolManager()
    return _tool_manager


__all__ = [
    "BaseTool",
    "AVAILABLE_TOOLS",
    "get_tool",
    "list_tools",
    "ToolManager",
    "RealTimeToolManager",
    "get_tool_manager",
]
