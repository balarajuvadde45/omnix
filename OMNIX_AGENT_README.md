# Omnix Agent = God

An intelligent LLM-based agent that understands and fulfills user requests with god-like capabilities.

## Philosophy

Just as a god existed on earth with all powers to fulfill any request instantly, **Omnix Agent = God** fulfills user requests with:
- Deep understanding of intent
- Intelligent reasoning
- Instant responses
- Adaptive learning from interactions

## Key Features

✅ **LLM-Only Tools** - Agent uses intelligent reasoning, not hardcoded tool names
✅ **Markdown Prompts** - System prompts defined in markdown for easy editing
✅ **Context-Based Storage** - Uses cache files with context_id (no database needed yet)
✅ **Learning System** - Learns from each interaction and adapts behavior
✅ **MCP Server Ready** - Real-time tools separated for future MCP integration

## Architecture

```
User Request
    ↓
Omnix Agent (LLM-based reasoning)
    ↓
Agent Tools (LLM Tools for understanding)
    ↓
Markdown Prompts (System instructions)
    ↓
Cache Storage (context_id based)
    ↓
Response to User

Later: MCP Server Integration for Real-time Tools
```

## Directory Structure

```
Omnix/
├── prompts/                    # Markdown prompt files
│   ├── system_prompt.md       # Main system prompt
│   ├── service_discovery.md   # Service finding instructions
│   └── food_ordering.md       # Food ordering instructions
│
├── cache/                      # Local cache storage (JSON files)
│   └── [context_id].json      # User session context
│
├── app/
│   ├── god_level_agent.py     # Main Omnix Agent (OmnixAgent class)
│   ├── agent_tools.py         # LLM tools registry
│   ├── cache_manager.py       # Cache and context management
│   ├── config.py              # Configuration
│   ├── routes.py              # API routes
│   └── ...other modules
│
├── examples_usage.py           # Usage examples
├── main.py                     # Entry point
└── README.md                   # This file
```

## Types of Tools

### Agent Tools (LLM Tools)
Used by the agent to reason and understand requests. These are:
- `service_discovery_tool` - Help agent understand how to find services
- `food_discovery_tool` - Help agent understand food options
- `extract_intent_tool` - Help agent parse user intent
- ... and more (see `app/agent_tools.py`)

### Real-Time Tools (Coming in MCP Server)
Actual integrations with external services:
- Google Maps API calls
- Twilio calls/SMS
- Food ordering APIs
- Payment processing
- ... and more (will be in MCP server)

## Getting Started

### 1. Start a New Session

```python
from app.god_level_agent import OmnixAgent

agent = OmnixAgent(user_id=1)
context_id = await agent.start_session()
```

### 2. Process a Request

```python
response = await agent.process_request(
    user_request="Find me a plumber in Ongole, AP",
    user_location="Ongole, AP",
    user_preferences={"min_rating": 4.0}
)

print(response["response"])  # Agent's response
print(response["context_id"])  # Save for follow-ups
```

### 3. Handle Follow-ups

```python
# Restore previous session
await agent.restore_session(context_id)

# Ask follow-up question
response = await agent.handle_follow_up(
    "What about electricians in the same area?"
)
```

## Examples

See `examples_usage.py` for complete working examples:

```bash
python examples_usage.py
```

## System Prompts

Prompts are defined in markdown files in the `prompts/` directory:

- `system_prompt.md` - Main system instructions
- `service_discovery.md` - Instructions for finding services
- `food_ordering.md` - Instructions for food ordering

Edit these markdown files to customize agent behavior. **No Python code changes needed!**

## Cache System

User data is stored in local JSON cache files:

```
cache/
├── a1b2c3d4.json  # User context for session a1b2c3d4
├── e5f6g7h8.json  # User context for session e5f6g7h8
└── ...
```

Each cache file contains:
- Conversation history
- User preferences
- Learned behaviors
- Interaction count
- Location history

**Future**: Replace with PostgreSQL or Redis for production.

## Learning System

Agent learns from each interaction by:

1. **Recording service interests** - Tracks which services user is interested in
2. **Saving preferences** - Remembers user preferences
3. **Tracking locations** - Learns user's common locations
4. **Building user profile** - Uses this for personalization

The learning data is stored in the cache and used to improve future responses.

## Agent Reasoning

When you ask the agent something, it:

1. **Understands your intent** - Parses what you really want (not just keywords)
2. **Considers context** - Uses conversation history and preferences
3. **Reasons about approach** - Decides which tools to use
4. **Generates response** - Creates intelligent, contextual answer
5. **Learns for next time** - Saves interaction for future improvements

## API Response Format

All agent responses follow this format:

```json
{
  "success": true,
  "response": "Your answer to the user",
  "context_id": "a1b2c3d4",
  "user_id": 1,
  "timestamp": "2026-04-15T10:30:00Z",
  "metadata": {
    "tool_calls": [],
    "confidence": 0.95,
    "source": "agent_reasoning"
  }
}
```

## Configuration

Set these environment variables in `.env`:

```
ANTHROPIC_API_KEY=your_api_key_here
MODEL_NAME=claude-3-5-sonnet-20241022
```

## Next Steps

1. ✅ Omnix Agent (LLM-only tools) - COMPLETE
2. ⏳ MCP Server for real-time tools (Google Maps, Twilio, etc.)
3. ⏳ Production cache upgrade (PostgreSQL/Redis)
4. ⏳ Web UI for easy interaction
5. ⏳ Mobile integration

## Philosophy Deep Dive

> "Just think that god existed on earth so, of course god has all the powers on the earth and he can do anything. If a man asks anything to god, god will give him in seconds."

This is our vision for Omnix Agent:

- **Omniscience** - Understands any request, no matter how complex
- **Omnipotence** - Can fulfill any request (within system limits)
- **Omnipresence** - Always available, instant responses
- **Omnibenevolence** - Helpful, respectful, user-focused

The agent becomes "god-level" through:
1. Intelligent reasoning (not hardcoded responses)
2. Deep context understanding
3. Continuous learning and adaptation
4. Instant, accurate responses

## No More Hardcoding

**Old Way** ❌
```python
if tool_name == "search_tool":
    return mock_data  # Hardcoded
```

**New Way** ✅
```python
# LLM understands user intent
# Calls appropriate tools intelligently
# Uses reasoning to generate response
```

## Contributing

To add new capabilities:

1. Update `prompts/system_prompt.md` with new instructions
2. Add new agent tools to `app/agent_tools.py`
3. Test with `examples_usage.py`

## Support

For issues or questions, check:
- `examples_usage.py` - Usage examples
- `prompts/` - Prompt definitions
- `app/god_level_agent.py` - Main agent code
- `app/cache_manager.py` - Cache operations

---

**Omnix Agent = God** 🚀

*Intelligent. Adaptive. Instant.*
