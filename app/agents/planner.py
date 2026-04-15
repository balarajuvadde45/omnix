"""
Planner - Multi-step action planning
"""

import logging
from typing import Dict, List, Any, Optional

logger = logging.getLogger(__name__)


class PlanStep:
    """Represents a single step in a plan"""
    
    def __init__(self, action: str, tool: str, parameters: Dict[str, Any]):
        self.action = action
        self.tool = tool
        self.parameters = parameters
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "action": self.action,
            "tool": self.tool,
            "parameters": self.parameters
        }


class Planner:
    """Plan multi-step actions"""
    
    def __init__(self):
        self.max_steps = 5
    
    def create_plan(
        self,
        intent: str,
        entities: Dict[str, Any],
        available_tools: List[str]
    ) -> List[PlanStep]:
        """Create action plan"""
        try:
            logger.info(f"Creating plan for intent: {intent}")
            
            steps = []
            
            # Route to appropriate tools based on intent
            if intent == "search":
                steps.append(PlanStep(
                    action="search_services",
                    tool="search_services",
                    parameters=entities
                ))
            
            elif intent == "booking":
                steps.append(PlanStep(
                    action="book_service",
                    tool="book_service",
                    parameters=entities
                ))
            
            elif intent == "payment":
                steps.append(PlanStep(
                    action="process_payment",
                    tool="process_payment",
                    parameters=entities
                ))
            
            return steps[:self.max_steps]
        except Exception as e:
            logger.error(f"Error creating plan: {e}")
            raise
    
    def validate_plan(self, steps: List[PlanStep], available_tools: List[str]) -> bool:
        """Validate plan against available tools"""
        for step in steps:
            if step.tool not in available_tools:
                logger.warning(f"Tool not available: {step.tool}")
                return False
        return True
