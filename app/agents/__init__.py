"""
Agents package - Import agent components here
"""

from app.agents.omnix_agent import OmnixAgent, get_omnix_agent
from app.agents.intent_recognizer import IntentRecognizer, IntentType
from app.agents.planner import Planner, PlanStep


def get_agent(agent_name: str = "omnix") -> OmnixAgent:
    """Compatibility shim: all agent requests resolve to OmnixAgent."""
    _ = agent_name
    return get_omnix_agent()


__all__ = [
    "OmnixAgent",
    "get_omnix_agent",
    "IntentRecognizer",
    "IntentType",
    "Planner",
    "PlanStep",
    "get_agent",
]
