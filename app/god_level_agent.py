"""
God-Level Agent Orchestrator - Prompt-Based Integration

Integrates:
- Prompt-based reasoning (NOT hardcoded tools)
- Real-world service APIs
- Dynamic tool selection
- Adaptive behavior

This is the CORRECTED architecture that makes Omnix truly god-level.
"""

import logging
import json
from typing import Dict, List, Any, Optional, Callable
from datetime import datetime
from anthropic import AsyncAnthropic

from app.prompt_engine import PromptBasedOrchestration, PromptBuilder
from app.real_services import IntegratedServiceManager
from app.config import get_settings

logger = logging.getLogger(__name__)


class GodLevelAgent:
    """
    The TRUE god-level agent that is PROMPT-DRIVEN and ADAPTIVE.
    
    Key difference from old system:
    - NOT hardcoded tools
    - Prompt-based reasoning
    - Dynamic API calls
    - Real-world integration
    - Learns and adapts
    """
    
    def __init__(self, user_id: int, agent_id: str = "omnix"):
        self.user_id = user_id
        self.agent_id = agent_id
        self.settings = get_settings()
        self.client = AsyncAnthropic(api_key=self.settings.ANTHROPIC_API_KEY)
        
        # Core systems
        self.prompt_builder = PromptBuilder()
        self.orchestrator = PromptBasedOrchestration()
        self.services = IntegratedServiceManager()
        
        # Conversation state
        self.conversation_history: List[Dict] = []
        self.interaction_count = 0
        self.user_profile: Dict[str, Any] = {
            "preferences": {},
            "history": [],
            "learned_behaviors": {},
        }
    
    async def understand_and_execute(
        self,
        user_request: str,
        user_location: str = "Unknown",
        user_preferences: Dict = None,
        memories: List[Dict] = None,
        skills: List[Dict] = None,
    ) -> Dict[str, Any]:
        """
        MAIN ENTRY POINT - Prompt-based orchestration
        
        Flow:
        1. Understand user intent from natural language
        2. Build adaptive prompt with context
        3. LLM decides what to do (NOT hardcoded)
        4. Execute real APIs dynamically
        5. Return results to user
        6. Learn from interaction
        """
        
        self.interaction_count += 1
        logger.info(f"\n{'='*60}")
        logger.info(f"🤖 Interaction #{self.interaction_count} for user {self.user_id}")
        logger.info(f"   Request: {user_request[:100]}")
        logger.info(f"{'='*60}\n")
        
        # Prepare user context
        user_context = {
            "user_id": self.user_id,
            "location": user_location,
            "preferences": user_preferences or self.user_profile["preferences"],
            "history": self.user_profile["history"][-5:],  # Last 5 interactions
        }
        
        # Main orchestration with prompt-based reasoning
        result = await self.orchestrator.orchestrate_request(
            user_id=self.user_id,
            user_request=user_request,
            user_context=user_context,
            memories=memories or [],
            skills=skills or [],
            conversation_history=self.conversation_history,
            llm_call=self._call_llm
        )
        
        # Learn from this interaction
        await self._learn_from_interaction(user_request, result)
        
        # Update conversation history
        self.conversation_history.append({
            "role": "user",
            "content": user_request
        })
        self.conversation_history.append({
            "role": "assistant",
            "content": result.get("response", "")
        })
        
        return {
            "success": True,
            "response": result.get("response"),
            "interaction_id": f"INT_{datetime.utcnow().timestamp()}",
            "user_id": self.user_id,
            "iterations": result.get("iterations", 1),
        }
    
    async def _call_llm(
        self,
        system: str,
        messages: List[Dict]
    ) -> str:
        """
        Call Claude with the prompt-based reasoning.
        
        The SYSTEM prompt is what makes this agent smart.
        Not the tools, but the understanding of what to do.
        """
        
        logger.info("📞 Calling LLM for reasoning...")
        
        try:
            response = await self.client.messages.create(
                model=self.settings.MODEL_NAME,
                max_tokens=2000,
                system=system,
                messages=messages,
            )
            
            response_text = response.content[0].text
            logger.info(f"✅ LLM Response: {response_text[:150]}...")
            
            return response_text
        
        except Exception as e:
            logger.error(f"❌ LLM Error: {e}")
            raise
    
    async def _learn_from_interaction(
        self,
        user_request: str,
        result: Dict
    ) -> None:
        """
        Learn from each interaction to become smarter over time.
        This is what makes it ADAPTIVE.
        """
        
        # Extract insights from request
        request_lower = user_request.lower()
        
        # Track service interests
        for service in ["plumber", "doctor", "restaurant", "mechanic", "hotel"]:
            if service in request_lower:
                self.user_profile["learned_behaviors"].setdefault(
                    f"interest_{service}",
                    0
                )
                self.user_profile["learned_behaviors"][f"interest_{service}"] += 1
        
        # Track location interests
        if "location" in result:
            self.user_profile["history"].append({
                "timestamp": datetime.utcnow().isoformat(),
                "request": user_request,
                "location": result.get("location"),
            })
        
        logger.info(f"📚 Learned from interaction: {self.user_profile['learned_behaviors']}")
    
    async def handle_follow_up(
        self,
        follow_up: str
    ) -> Dict[str, Any]:
        """
        Handle follow-up questions in the same conversation.
        This is where ADAPTIVE behavior happens.
        """
        
        logger.info(f"↪️ Follow-up: {follow_up}")
        
        # Continue with context from previous conversation
        return await self.understand_and_execute(
            user_request=follow_up,
            user_location=self.user_profile.get("last_location", "Unknown"),
            user_preferences=self.user_profile["preferences"],
        )


class PromptBasedAPIRouter:
    """
    Routes LLM decisions to the right API service.
    
    THIS REPLACES HARDCODED TOOL CALLING.
    Instead of fixing specific tools, it dynamically calls what's needed.
    """
    
    def __init__(self, services: IntegratedServiceManager):
        self.services = services
    
    async def route_request(
        self,
        agent_intent: str,
        parameters: Dict
    ) -> Dict:
        """
        Route to appropriate service based on agent's intent.
        NOT based on hardcoded tool names.
        """
        
        intent_lower = agent_intent.lower().strip()
        
        logger.info(f"🛣️ Routing: Intent={intent_lower}, Params={parameters}")
        
        # Smart routing based on what agent wants to do
        if "find" in intent_lower or "search" in intent_lower:
            service_type = parameters.get("service_type", "service")
            location = parameters.get("location", "Unknown")
            logger.info(f"   → Finding {service_type} in {location}")
            return await self.services.handle_service_request(
                "find",
                service_type=service_type,
                location=location
            )
        
        elif "call" in intent_lower or "phone" in intent_lower:
            phone = parameters.get("phone")
            logger.info(f"   → Calling {phone}")
            return await self.services.handle_service_request(
                "call",
                to_phone=phone
            )
        
        elif "book" in intent_lower or "appointment" in intent_lower:
            logger.info(f"   → Booking appointment")
            return await self.services.handle_service_request(
                "book",
                **parameters
            )
        
        elif "price" in intent_lower or "cost" in intent_lower:
            logger.info(f"   → Getting pricing")
            return await self.services.handle_service_request(
                "pricing",
                **parameters
            )
        
        elif "direction" in intent_lower or "location" in intent_lower:
            logger.info(f"   → Getting directions")
            return await self.services.handle_service_request(
                "directions",
                **parameters
            )
        
        else:
            logger.warning(f"   → Unknown intent: {agent_intent}")
            return {"error": f"Don't know how to: {agent_intent}"}


async def example_real_world_flow():
    """
    Example of how the god-level agent SHOULD work.
    This is the corrected flow.
    """
    
    # Create agent
    agent = GodLevelAgent(user_id=1)
    
    # User: "Find me a plumber in Ongole, AP today"
    result = await agent.understand_and_execute(
        user_request="Find me a plumber in Ongole, AP today",
        user_location="Ongole, AP",
        user_preferences={"min_rating": 4.0, "preferred_language": "Telugu"}
    )
    
    print("\n" + "="*60)
    print("RESULT:")
    print(json.dumps(result, indent=2))
    print("="*60)
    
    # Agent learns from this and adapts
    # Next request would be more intelligent
    
    # User: "Can you call number 1 and check availability tomorrow?"
    result2 = await agent.handle_follow_up(
        "Can you call the first one and check availability tomorrow?"
    )
    
    print("\n" + "="*60)
    print("FOLLOW-UP RESULT:")
    print(json.dumps(result2, indent=2))
    print("="*60)
