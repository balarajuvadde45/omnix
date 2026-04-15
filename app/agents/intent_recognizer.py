"""
Intent Recognizer - Identify user intent
"""

import logging
from typing import Dict, Any, Optional
from enum import Enum

logger = logging.getLogger(__name__)


class IntentType(str, Enum):
    """Available intent types"""
    SEARCH = "search"
    BOOKING = "booking"
    PAYMENT = "payment"
    INFORMATION = "information"
    HELP = "help"
    UNKNOWN = "unknown"


class IntentRecognizer:
    """Recognize user intents"""
    
    def __init__(self):
        self.intent_keywords = {
            IntentType.SEARCH: ["find", "search", "look for", "nearby", "where"],
            IntentType.BOOKING: ["book", "schedule", "appointment", "reserve"],
            IntentType.PAYMENT: ["pay", "charge", "bill", "payment"],
            IntentType.INFORMATION: ["tell", "explain", "what", "how", "why"],
            IntentType.HELP: ["help", "assist", "support", "error", "problem"]
        }
    
    def recognize(self, message: str) -> Dict[str, Any]:
        """Recognize intent from message"""
        try:
            message_lower = message.lower()
            
            # Check keywords
            for intent, keywords in self.intent_keywords.items():
                if any(kw in message_lower for kw in keywords):
                    confidence = self._calculate_confidence(message_lower, keywords)
                    return {
                        "intent": intent,
                        "confidence": confidence,
                        "entities": self._extract_entities(message)
                    }
            
            return {
                "intent": IntentType.UNKNOWN,
                "confidence": 0.0,
                "entities": []
            }
        except Exception as e:
            logger.error(f"Error recognizing intent: {e}")
            raise
    
    def _calculate_confidence(self, message: str, keywords: list) -> float:
        """Calculate confidence score"""
        count = sum(1 for kw in keywords if kw in message)
        return min(count / len(keywords), 1.0)
    
    def _extract_entities(self, message: str) -> list:
        """Extract entities from message"""
        # Placeholder for entity extraction
        return []
