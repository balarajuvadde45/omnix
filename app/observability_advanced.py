"""
Arize Phoenix Observability Setup
Real-time LLM monitoring, tracing, and debugging
"""

import logging
import os
from typing import Optional, Dict, Any
from datetime import datetime
import json

logger = logging.getLogger(__name__)

# Try importing Phoenix, but don't fail if not available
try:
    from phoenix.core.tracer import Tracer
    from phoenix.trace import SpanProcessor
    PHOENIX_AVAILABLE = True
except ImportError:
    PHOENIX_AVAILABLE = False
    logger.warning("⚠️ Arize Phoenix not installed - observability disabled")


class PhoenixObservability:
    """Advanced observability with Arize Phoenix"""
    
    def __init__(self, enabled: bool = True, endpoint: Optional[str] = None, api_key: Optional[str] = None):
        """
        Initialize Phoenix observability
        
        Args:
            enabled: Enable observability
            endpoint: Phoenix server endpoint
            api_key: Phoenix API key
        """
        self.enabled = enabled and PHOENIX_AVAILABLE
        self.endpoint = endpoint or os.getenv("PHOENIX_ENDPOINT")
        self.api_key = api_key or os.getenv("PHOENIX_API_KEY")
        self.tracer: Optional[Tracer] = None
        self.traces: Dict[str, Any] = {}
        
        if self.enabled:
            self._initialize()
    
    def _initialize(self):
        """Initialize Phoenix tracer"""
        try:
            if PHOENIX_AVAILABLE and self.endpoint:
                from phoenix.core.tracer import Tracer as PhoenixTracer
                
                self.tracer = PhoenixTracer(
                    endpoint=self.endpoint,
                    api_key=self.api_key,
                )
                logger.info("✅ Phoenix observability initialized")
        except Exception as e:
            logger.warning(f"⚠️ Failed to initialize Phoenix: {e}")
            self.enabled = False
    
    def record_agent_call(
        self,
        agent_name: str,
        input_text: str,
        output_text: str,
        user_id: Optional[int] = None,
        metadata: Optional[Dict] = None,
    ):
        """Record agent execution"""
        try:
            if not self.enabled:
                return
            
            trace_data = {
                "timestamp": datetime.utcnow().isoformat(),
                "agent": agent_name,
                "user_id": user_id,
                "input": input_text,
                "output": output_text,
                "metadata": metadata or {},
            }
            
            # Store locally
            trace_id = f"{agent_name}:{user_id}:{datetime.utcnow().timestamp()}"
            self.traces[trace_id] = trace_data
            
            # Send to Phoenix if available
            if self.tracer:
                try:
                    self.tracer.log_span(
                        name=f"agent.{agent_name}",
                        input_mimetype="text/plain",
                        input_value=input_text,
                        output_mimetype="text/plain",
                        output_value=output_text,
                        metadata=trace_data,
                    )
                except Exception as e:
                    logger.debug(f"Failed to log span to Phoenix: {e}")
        
        except Exception as e:
            logger.error(f"Error recording agent call: {e}")
    
    def record_tool_execution(
        self,
        tool_name: str,
        parameters: Dict,
        result: Any,
        duration_ms: float,
        user_id: Optional[int] = None,
        error: Optional[str] = None,
    ):
        """Record tool execution"""
        try:
            if not self.enabled:
                return
            
            trace_data = {
                "timestamp": datetime.utcnow().isoformat(),
                "tool": tool_name,
                "user_id": user_id,
                "parameters": parameters,
                "result": str(result)[:1000],  # Limit result size
                "duration_ms": duration_ms,
                "error": error,
                "success": error is None,
            }
            
            # Store locally
            trace_id = f"{tool_name}:{user_id}:{datetime.utcnow().timestamp()}"
            self.traces[trace_id] = trace_data
            
            # Send to Phoenix if available
            if self.tracer:
                try:
                    self.tracer.log_span(
                        name=f"tool.{tool_name}",
                        input_mimetype="application/json",
                        input_value=json.dumps(parameters),
                        output_mimetype="text/plain",
                        output_value=str(result)[:1000],
                        metadata=trace_data,
                    )
                except Exception as e:
                    logger.debug(f"Failed to log tool span to Phoenix: {e}")
        
        except Exception as e:
            logger.error(f"Error recording tool execution: {e}")
    
    def record_llm_call(
        self,
        model: str,
        prompt: str,
        response: str,
        tokens_used: Optional[Dict] = None,
        user_id: Optional[int] = None,
    ):
        """Record LLM API call"""
        try:
            if not self.enabled:
                return
            
            trace_data = {
                "timestamp": datetime.utcnow().isoformat(),
                "model": model,
                "user_id": user_id,
                "prompt_tokens": tokens_used.get("prompt_tokens") if tokens_used else None,
                "completion_tokens": tokens_used.get("completion_tokens") if tokens_used else None,
                "total_tokens": tokens_used.get("total_tokens") if tokens_used else None,
            }
            
            # Store locally
            trace_id = f"llm:{model}:{user_id}:{datetime.utcnow().timestamp()}"
            self.traces[trace_id] = trace_data
            
            # Send to Phoenix if available
            if self.tracer:
                try:
                    self.tracer.log_span(
                        name=f"llm.{model}",
                        input_mimetype="text/plain",
                        input_value=prompt[:1000],
                        output_mimetype="text/plain",
                        output_value=response[:1000],
                        metadata=trace_data,
                    )
                except Exception as e:
                    logger.debug(f"Failed to log LLM span to Phoenix: {e}")
        
        except Exception as e:
            logger.error(f"Error recording LLM call: {e}")
    
    def get_traces(self, limit: int = 100) -> list:
        """Get recent traces"""
        try:
            # Get last N traces
            trace_items = list(self.traces.items())[-limit:]
            return [{"id": k, **v} for k, v in trace_items]
        except Exception as e:
            logger.error(f"Error getting traces: {e}")
            return []
    
    def get_agent_analytics(self, agent_name: str) -> Dict:
        """Get analytics for agent"""
        try:
            agent_traces = [t for t in self.traces.values() if t.get("agent") == agent_name]
            
            if not agent_traces:
                return {"agent": agent_name, "calls": 0}
            
            return {
                "agent": agent_name,
                "calls": len(agent_traces),
                "error_rate": sum(1 for t in agent_traces if t.get("error")) / len(agent_traces),
                "last_called": agent_traces[-1].get("timestamp"),
            }
        except Exception as e:
            logger.error(f"Error getting agent analytics: {e}")
            return {}
    
    def health_check(self) -> Dict:
        """Check observability health"""
        try:
            status = {
                "observability_enabled": self.enabled,
                "phoenix_connected": self.tracer is not None,
                "traces_recorded": len(self.traces),
            }
            return status
        except Exception as e:
            logger.error(f"Error checking observability health: {e}")
            return {"observability_enabled": False, "error": str(e)}


# Global observability instance
_observability_instance: Optional[PhoenixObservability] = None


def get_observability() -> PhoenixObservability:
    """Get or create observability instance"""
    global _observability_instance
    if _observability_instance is None:
        from app.config_advanced import settings
        _observability_instance = PhoenixObservability(
            enabled=settings.observability.enabled,
            endpoint=settings.observability.phoenix_endpoint,
            api_key=settings.observability.phoenix_api_key,
        )
    return _observability_instance
