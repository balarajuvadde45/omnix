"""Tests for the Omnix realtime agent loop."""

from __future__ import annotations

import json

import pytest

from app.agents import OmnixAgent


class FakeLLMResponse:
    def __init__(self, content: str):
        self.content = content


class FakeLLM:
    def __init__(self, decisions):
        self.decisions = list(decisions)

    async def ainvoke(self, messages):
        _ = messages
        if not self.decisions:
            raise AssertionError("No fake LLM decisions left")
        return FakeLLMResponse(json.dumps(self.decisions.pop(0)))


@pytest.fixture
def agent():
    return OmnixAgent()


@pytest.mark.asyncio
async def test_agent_initialization(agent):
    assert agent is not None
    assert agent.model_name is not None
    assert len(agent.tools) > 0


@pytest.mark.asyncio
async def test_agent_process_request_responds_without_tool(agent):
    agent.llm = FakeLLM(
        [
            {
                "thought": "User needs advice first.",
                "action": "respond",
                "tool_name": None,
                "tool_args": {},
                "response": "Try a power reset first. I can also find a repair technician.",
                "next_steps": ["Find a nearby TV repair technician"],
            }
        ]
    )

    result = await agent.process_request(
        "My TV is not working properly",
        conversation_history=[],
        context={"user_id": 1},
    )

    assert result["success"] is True
    assert "power reset" in result["response"]
    assert result["tools_used"] == []


@pytest.mark.asyncio
async def test_agent_executes_llm_selected_tool(agent):
    agent.llm = FakeLLM(
        [
            {
                "thought": "User confirmed service help.",
                "action": "use_tool",
                "tool_name": "search_services",
                "tool_args": {
                    "service_type": "TV repair",
                    "location": "current location",
                },
                "response": "",
                "next_steps": [],
            },
            {
                "thought": "Search result is enough to report back.",
                "action": "respond",
                "tool_name": None,
                "tool_args": {},
                "response": "I found a nearby TV repair option and can call them next.",
                "next_steps": ["Call the repair technician"],
            },
        ]
    )

    result = await agent.process_request(
        "Find a TV repair shop",
        conversation_history=[],
        context={"user_id": 1},
    )

    assert result["success"] is True
    assert result["tools_used"] == ["search_services"]
    assert result["tool_results"][0]["result"]["status"] == "success"


@pytest.mark.asyncio
async def test_agent_enforces_nearby_service_tool_steps(agent):
    agent.llm = FakeLLM(
        [
            {
                "thought": "I should get location.",
                "action": "respond",
                "tool_name": None,
                "tool_args": {},
                "response": "Let me get your location first.",
                "next_steps": [],
            },
            {
                "thought": "I should search services.",
                "action": "respond",
                "tool_name": None,
                "tool_args": {},
                "response": "Now I will search nearby services.",
                "next_steps": [],
            },
            {
                "thought": "Report result.",
                "action": "respond",
                "tool_name": None,
                "tool_args": {},
                "response": "I found a nearby TV repair service.",
                "next_steps": ["Call the repair service"],
            },
            {
                "thought": "Book the service.",
                "action": "respond",
                "tool_name": None,
                "tool_args": {},
                "response": "I can book the slot.",
                "next_steps": [],
            },
        ]
    )

    result = await agent.process_request(
        "Connect me to a nearby TV repair technician and schedule a visit",
        conversation_history=[],
        context={"user_id": 1},
    )

    assert result["success"] is True
    assert result["tools_used"] == ["get_location", "search_services", "make_call", "book_service"]


@pytest.mark.asyncio
async def test_agent_resolves_option_one_from_conversation_history(agent):
    agent.llm = FakeLLM(
        [
            {
                "thought": "The user selected the service option.",
                "action": "respond",
                "tool_name": None,
                "tool_args": {},
                "response": "Let me help with that.",
                "next_steps": [],
            },
            {
                "thought": "Search after location.",
                "action": "respond",
                "tool_name": None,
                "tool_args": {},
                "response": "Searching now.",
                "next_steps": [],
            },
            {
                "thought": "Call the provider.",
                "action": "respond",
                "tool_name": None,
                "tool_args": {},
                "response": "Calling now.",
                "next_steps": [],
            },
            {
                "thought": "Book the slot.",
                "action": "respond",
                "tool_name": None,
                "tool_args": {},
                "response": "Booking now.",
                "next_steps": [],
            },
        ]
    )

    result = await agent.process_request(
        "1",
        conversation_history=[
            {
                "role": "assistant",
                "content": "I can help arrange a repair visit.",
                "next_steps": [
                    "Connect me to a nearby TV repair technician and schedule a visit.",
                    "Walk me through troubleshooting step by step.",
                ],
            }
        ],
        context={"user_id": 1},
    )

    assert result["success"] is True
    assert result["resolved_message"].startswith("The user selected option 1")
    assert result["tools_used"] == ["get_location", "search_services", "make_call", "book_service"]
