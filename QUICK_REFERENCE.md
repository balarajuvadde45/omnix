# 🎯 Omnix Quick Reference - Developer Cheatsheet

## In 30 Seconds

Omnix is a god-level agent platform that combines:
- Smart JSON parsing for tool calling
- Three-tier intelligent memory  
- Skill-based knowledge injection
- Zero-code extensions
- Multi-agent coordination
- Streaming tool execution

**Result? Agents that are fast, smart, and adaptable.**

---

## Core Files & What They Do

| File | Purpose |
|------|---------|
| `agent_core.py` | Agent implementation (message loop, dirty JSON parsing, extensions) |
| `advanced_memory.py` | Three-tier memory (short/long/episodic with compression) |
| `skill_system.py` | SKILL.md discovery & injection |
| `extension_system.py` | Hook system for customization |
| `god_level_omnix.py` | Unified orchestration coordinator |
| `routes_omnix.py` | REST API endpoints |
| `main.py` | App startup + router configuration |

---

## Quick Start Commands

```bash
# Install dependencies
pip install fastapi uvicorn anthropic pydantic numpy scikit-learn

# Run the server
python app/main.py

# Test orchestration
curl -X POST http://localhost:8000/api/v1/orchestrate \
  -H "Content-Type: application/json" \
  -d '{"user_id": 1, "request": "What is 2+2?"}'
```

---

## How to Use It

### Basic Orchestration
```python
from app.god_level_omnix import GodLevelOmnixSystem

omnix = GodLevelOmnixSystem()
result = await omnix.orchestrate(
    user_id=1,
    request="Find me a good restaurant",
    mode="intelligent"  # Auto-selects seq/parallel modes
)
print(result)
```

### Query Memory
```python
# Search user's memory
memories = omnix.memory_system.query_memories(
    user_id=1,
    query="restaurants I visited",
    top_k=5
)

for mem in memories:
    print(f"{mem.content} (score: {mem.relevance_score:.2f})")
```

### List Available Skills
```python
# Discover skills
skills = omnix.skill_system.discover_skills()

# Search for specific ones
db_skills = omnix.skill_system.search_skills("database")

for skill in db_skills:
    print(f"Skill: {skill.name}")
    print(f"  Version: {skill.version}")
    print(f"  Tools: {skill.allowed_tools}")
```

### Get System Info
```python
# Check health
health = await omnix.health()
print(health)

# Get stats
info = omnix.get_system_info()
print(f"Agents: {len(info['agents'])}")
print(f"Memory Usage: {info['memory_mb']}MB")
print(f"Extensions: {info['extensions_count']}")
```

---

## Hook System (Extensions)

### Available Hooks

```python
from app.extension_system import ExtensionHook

Hooks = {
    # Agent lifecycle
    AGENT_INIT,           # Agent created
    AGENT_READY,          # Ready for requests
    AGENT_SHUTDOWN,       # Shutting down
    
    # Request flow
    REQUEST_START,        # Request received
    REQUEST_END,          # Request completed
    
    # LLM interaction
    LLM_BEFORE,          # Before LLM call
    LLM_AFTER,           # After LLM call
    LLM_STREAM,          # Per stream chunk
    
    # Tool execution
    TOOL_BEFORE,         # Before tool exec
    TOOL_AFTER,          # After tool exec
    TOOL_ERROR,          # Tool failed
    
    # Memory
    MEMORY_STORE,        # Storing memory
    MEMORY_QUERY,        # Querying memory
    MEMORY_COMPRESS,     # Compressing
}
```

### Create an Extension

```python
from app.extension_system import Extension, ExtensionHook

class LoggingExtension(Extension):
    def __init__(self):
        super().__init__("logging")
        self.register_hook(ExtensionHook.TOOL_BEFORE, self.log_tool_before)
        self.register_hook(ExtensionHook.TOOL_AFTER, self.log_tool_after)
    
    async def log_tool_before(self, context):
        tool_name = context.data["tool_name"]
        print(f"🔧 Executing tool: {tool_name}")
    
    async def log_tool_after(self, context):
        result = context.data.get("result")
        print(f"✓ Tool completed")

# Register it
omnix.extension_system.register_extension(LoggingExtension())
```

---

## Create a Skill

### 1. Create SKILL.md file

```markdown
---
name: web-scraper
description: Extract data from websites
version: 1.0.0
author: Your Name
tags: [web, scraping, data]
triggers: [scrape, website, fetch, web data]
allowed-tools: [web_fetch, html_parse, code_executor]
compatibility: Claude, GPT-4
license: MIT
---

# Web Scraping Expertise

When scraping websites:
- Always respect robots.txt and ToS
- Use proper headers and delays
- Handle JavaScript-rendered content
- Extract structured data (JSON/CSV)
- Handle errors gracefully

## Examples

```python
# Example 1: Basic scraping
from bs4 import BeautifulSoup
response = requests.get(url)
soup = BeautifulSoup(response.text, 'html.parser')
items = soup.find_all('div', class_='item')
```

## Best Practices

1. Set User-Agent headers
2. Implement exponential backoff
3. Parse with BeautifulSoup or lxml
4. Return structured data
```

### 2. Place in skills directory

```
skills/
├── web-scraper/
│   └── SKILL.md          # Will auto-discover!
├── database-expert/
│   └── SKILL.md
└── api-integrations/
    └── SKILL.md
```

### 3. Done! It auto-loads

System discovers and injects for relevant tasks automatically.

---

## Dirty JSON Parsing (The Secret Sauce)

### What It Handles

```python
# Malformed input
{
  "tool_name": "search'
  "args": {query: "python"},
  "extra": "ignored"  <-- trailing comma
}

# → Extracts valid JSON anyway!
```

### How It Works

```python
from app.agent_core import OmnixAgent

agent = OmnixAgent(...)

# It automatically parses:
text = 'Some text {"tool": "search"} more text'
parsed = agent.parse_tool_call(text)
# → Returns: {"tool": "search"}
```

---

## Memory System Cheatsheet

### Store a Memory
```python
await omnix.memory_system.store_memory(
    user_id=1,
    category="interactions",
    content="User prefers restaurants in downtown",
    tags=["preference", "location"]
)
```

### Query Memories
```python
# By keyword
memories = omnix.memory_system.query_memories(
    user_id=1,
    query="restaurant preferences",
    top_k=5
)

# By category
memories = omnix.memory_system.get_category_memories(
    user_id=1,
    category="interactions",
    limit=10
)

# By tag
memories = omnix.memory_system.get_tagged_memories(
    user_id=1,
    tag="preference",
    limit=10
)
```

### Check Memory Usage
```python
stats = omnix.memory_system.get_user_stats(user_id=1)

print(f"Short-term: {stats['short_term_tokens']} tokens")
print(f"Long-term: {stats['long_term_tokens']} tokens")
print(f"Episodic: {stats['episodic_tokens']} tokens")
print(f"Total: {stats['total_tokens']} tokens")
print(f"Compression needed: {stats['compression_needed']}")
```

---

## Common Patterns

### Pattern 1: Multi-Step Task
```python
# System auto-parallelizes independent steps!
result = await omnix.orchestrate(
    user_id=1,
    request="Find me 3 flights, 3 hotels, and 3 cars in NYC",
    mode="intelligent"  # → Parallel execution
)
```

### Pattern 2: Human Intervention
```python
task = asyncio.create_task(omnix.orchestrate(...))

# Wait for agent to process
await asyncio.sleep(2)

# Intervene with new info
omnix.intervene(user_id=1, message="Only show 4-star hotels")

result = await task
```

### Pattern 3: Custom Tool Chain
```python
# Agent sees these tools available
tools = {
    "search": search_function,
    "fetch": fetch_page,
    "extract": extract_data,
    "format": format_results,
}

# And chains them automatically:
# search → fetch → extract → format → result
```

---

## API Endpoints Quick Ref

```
POST  /api/v1/orchestrate
      Main entry point. Request: {user_id, request, mode}

GET   /api/v1/health
      System health check

GET   /api/v1/system/info
      System statistics and info

GET   /api/v1/skills/search?q=<query>
      Search available skills
      Returns: [{name, version, description, tools, ...}]

GET   /api/v1/skills/discover
      List all discovered skills

POST  /api/v1/memory/query
      Search user memory. Body: {user_id, query, top_k}
      Returns: [{content, score, tags, ...}]

GET   /api/v1/memory/history/{user_id}
      Get user's memory history (paginated)

GET   /api/v1/memory/stats/{user_id}
      Get memory usage stats

GET   /api/v1/agents/state/{user_id}
      Get agent state for user

POST  /api/v1/agents/intervene
      Intervene during execution. Body: {user_id, message}

GET   /api/v1/tools/discover
      List available tools

POST  /api/v1/tools/execute
      Execute a tool directly

GET   /api/v1/extensions
      List loaded extensions and hooks
```

---

## Debug Mode

Enable detailed logging:

```python
import logging

logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger("omnix")

# Now you'll see:
# - Memory queries and compression
# - LLM calls and streaming
# - Tool execution and chains
# - JSON parsing attempts
# - Extension hook firings
```

---

## Performance Tips

1. **Use intelligent mode** - Auto-optimizes seq/parallel
2. **Keep skills focused** - Smaller load faster
3. **Monitor memory** - Compress before it hits 90%
4. **Use streaming** - Tools start mid-response
5. **Cache skills** - Loaded once, used often
6. **Batch requests** - Amortize startup costs

---

## Common Issues & Fixes

| Problem | Solution |
|---------|----------|
| Tools not calling | Check dirty JSON parser, enable debug logging |
| Memory growing fast | Reduce MAX_SHORT_TERM_TOKENS, compress more |
| Skills not injecting | Check SKILL.md format, run discover endpoint |
| High latency | Check tool times, use parallel mode |
| Crashes on JSON | Parser has fallback, check logs |
| Memory OOM | Archive old records, adjust tier sizes |
| Extensions not firing | Check hook names, registration order |

---

## Testing

```bash
# Test health
curl http://localhost:8000/api/v1/health

# Test orchestration
curl -X POST http://localhost:8000/api/v1/orchestrate \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": 1,
    "request": "Tell me a joke"
  }'

# Check system info
curl http://localhost:8000/api/v1/system/info

# List skills
curl http://localhost:8000/api/v1/skills/discover

# Search memory
curl -X POST http://localhost:8000/api/v1/memory/query \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": 1,
    "query": "restaurants",
    "top_k": 5
  }'
```

---

## Next Steps

1. ✅ Read [GOD_LEVEL.md](GOD_LEVEL.md) for deep dive
2. ✅ Create a custom skill in `skills/`
3. ✅ Build an extension in `extensions/`
4. ✅ Test the API with curl or Postman
5. ✅ Monitor with `/api/v1/system/info`
6. ✅ Integrate into your app

---

**Let the god-level agent work for you!** 🚀

*Built to be simple. Powerful under the hood.*
