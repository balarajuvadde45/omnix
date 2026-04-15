"""
Test file for Omnix Agent
"""

import pytest
import asyncio
from app.agents import OmnixAgent


@pytest.fixture
def agent():
    """Create an agent instance"""
    return OmnixAgent()


@pytest.mark.asyncio
async def test_agent_initialization(agent):
    """Test agent initialization"""
    assert agent is not None
    assert agent.model_name is not None
    assert len(agent.tools) > 0


@pytest.mark.asyncio
async def test_agent_process_request(agent):
    """Test agent request processing"""
    result = await agent.process_request(
        "Find me a plumber",
        conversation_history=[],
        context={"user_id": 1}
    )
    
    assert result["success"] is not None
    assert "response" in result


# Add more agent tests as needed
