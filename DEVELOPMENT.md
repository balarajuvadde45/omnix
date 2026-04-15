# 🛠️ Omnix Development Guide - Building Tools & Skills

## Part 1: Creating Custom Tools

### What is a Tool?

A tool is an executable function that the agent can call to accomplish tasks.

Examples:
- Search the web
- Execute code
- Read/write files
- Call APIs
- Database queries
- Send emails

### Tool Schema

Every tool must define:
1. **name** - Unique identifier
2. **description** - What it does
3. **parameters** - Input schema (JSON)
4. **returns** - Output specification
5. **execute** - Async function

### Step 1: Create Tool File

Create `tools/web_search_tool.py`:

```python
from typing import Any, Dict
from pydantic import BaseModel, Field
import httpx

class WebSearchInput(BaseModel):
    """Input parameters for web search"""
    query: str = Field(..., description="Search query", max_length=200)
    num_results: int = Field(default=5, description="Number of results", ge=1, le=20)
    safe_mode: bool = Field(default=True, description="Enable safe search")

class WebSearchOutput(BaseModel):
    """Search results"""
    results: list[dict]
    total_found: int
    search_time_ms: float

class WebSearchTool:
    """Tool for searching the web"""
    
    def __init__(self):
        self.name = "web_search"
        self.description = "Search the web and return results with snippets"
        self.input_schema = WebSearchInput
        self.output_schema = WebSearchOutput
        self.max_tokens = 2000
    
    async def execute(self, **kwargs) -> Dict[str, Any]:
        """Execute web search"""
        try:
            # Parse input
            input_data = WebSearchInput(**kwargs)
            
            # Execute search (example with mock)
            results = await self._search(
                input_data.query,
                input_data.num_results,
                input_data.safe_mode
            )
            
            # Return formatted output
            return {
                "results": results,
                "total_found": len(results),
                "search_time_ms": 150.5,
                "status": "success"
            }
        
        except Exception as e:
            return {
                "error": str(e),
                "status": "error"
            }
    
    async def _search(self, query: str, num: int, safe: bool) -> list:
        """Actual search implementation"""
        # Call DuckDuckGo, Google, or other API
        results = []
        
        # Mock results for demo
        results.append({
            "title": f"Result for: {query}",
            "url": "https://example.com",
            "snippet": "This is a search result snippet...",
            "rank": 1
        })
        
        return results[:num]
    
    def get_json_schema(self) -> Dict:
        """Get JSON schema for API"""
        return {
            "name": self.name,
            "description": self.description,
            "input_schema": self.input_schema.model_json_schema(),
            "output_schema": self.output_schema.model_json_schema(),
            "max_tokens": self.max_tokens
        }
```

### Step 2: Register Tool

In `routes_omnix.py`, add to tool discovery:

```python
from tools.web_search_tool import WebSearchTool

# In initialization
AVAILABLE_TOOLS = {
    "web_search": WebSearchTool(),
    "code_execute": CodeExecuteTool(),
    "file_read": FileReadTool(),
    "file_write": FileWriteTool(),
    # ... add yours
}

@app.get("/api/v1/tools/discover")
async def discover_tools():
    """List available tools"""
    return {
        "tools": [tool.get_json_schema() for tool in AVAILABLE_TOOLS.values()],
        "count": len(AVAILABLE_TOOLS)
    }
```

### Step 3: Agent Can Now Use It

Agent sees the tool and calls it:

```
User: "Search for Python tutorials"

Agent Response:
{
  "tool_name": "web_search",
  "tool_args": {
    "query": "Python tutorials",
    "num_results": 10,
    "safe_mode": true
  }
}

System Executes → Returns search results
Agent Continues...
```

### Tool Best Practices

1. **Always validate input**
```python
input_data = WebSearchInput(**kwargs)  # Validates
```

2. **Return structured output**
```python
return {
    "results": [...],
    "status": "success",
    "metadata": {...}
}
```

3. **Handle errors gracefully**
```python
except Exception as e:
    return {
        "error": str(e),
        "status": "error",
        "suggestion": "Try with simpler query"
    }
```

4. **Set token limits**
```python
self.max_tokens = 2000  # Don't return huge outputs
```

5. **Add timeout protection**
```python
async with timeout(30):  # 30 second timeout
    result = await expensive_operation()
```

---

## Part 2: Creating Custom Skills

### What is a Skill?

A skill is a knowledge module that teaches the agent expertise in a domain.

### SKILL.md Format

```markdown
---
name: advanced-python
description: Expert-level Python programming knowledge
version: 1.0.0
author: Your Name
tags: [python, programming, best-practices]
triggers: [python, code, function, class, async]
allowed-tools: [code_executor, file_read, file_write]
compatibility: Claude, Claude Code, Cursor
license: MIT
---

# Advanced Python Expertise

## When to Use This Skill

Inject when user asks about:
- Python programming
- Code optimization
- Async/await patterns
- Performance tuning

## Core Concepts

### 1. Type Hints

Always use type hints for clarity:

```python
def fetch_data(url: str, timeout: int = 10) -> Dict[str, Any]:
    """Fetch data from URL with timeout."""
    pass
```

### 2. Async Patterns

For I/O-bound work:

```python
async def fetch_multiple(urls: list[str]) -> list[dict]:
    """Fetch multiple URLs concurrently."""
    tasks = [fetch_url(url) for url in urls]
    return await asyncio.gather(*tasks)
```

### 3. Error Handling

Never silence errors:

```python
try:
    result = dangerous_operation()
except SpecificError as e:
    logger.error(f"Failed: {e}")
    raise  # Re-raise or return None
```

## Common Patterns

### Pattern 1: Resource Management

```python
async with httpx.AsyncClient() as client:
    response = await client.get(url)
```

### Pattern 2: Pagination

```python
def paginate(items: list, page_size: int = 10):
    for i in range(0, len(items), page_size):
        yield items[i:i+page_size]
```

### Pattern 3: Caching

```python
from functools import lru_cache

@lru_cache(maxsize=128)
def expensive_computation(x: int) -> int:
    return result
```

## Performance Tips

1. Use `list comprehension` over `for` loops
2. Prefer `dict.get()` over catching `KeyError`
3. Use `generators` for large datasets
4. Profile with `cProfile` before optimizing

## Anti-Patterns to Avoid

❌ Global mutable state
❌ Silent exceptions
❌ Deeply nested code
❌ Type: ignore comments
❌ Circular imports

## Tools You Can Use

- `code_executor` - Run Python code
- `file_read` - Read Python files
- `file_write` - Write Python code

## Example Usage

User: "How do I optimize my Python code?"

Agent will:
1. See trigger: "python" + "optimize"
2. Inject this skill
3. Have patterns and best practices
4. Provide expert advice
```

### Where to Put Skills

Create directory structure:

```
skills/
├── advanced-python/
│   └── SKILL.md
├── web-development/
│   └── SKILL.md
├── database-optimization/
│   └── SKILL.md
└── api-design/
    └── SKILL.md
```

### System Auto-Discovers

No registration needed! The skill system:
1. Scans `skills/` directory
2. Finds all `SKILL.md` files
3. Parses frontmatter
4. Indexes by name, triggers, tags
5. Injects when relevant

### Skill Best Practices

1. **Be specific and focused**
```yaml
# ✅ Good - one domain
name: sql-query-optimization

# ❌ Bad - too broad
name: database-everything
```

2. **Include concrete examples**
```markdown
## Examples

```python
# Good query
SELECT id, name FROM users WHERE active = 1 LIMIT 100

# Avoid
SELECT * FROM users
```
```

3. **Use trigger phrases carefully**
```yaml
triggers: [database, SQL, query, optimize, slow]  # ✅ Relevant

triggers: [thing, stuff, data]  # ❌ Too generic
```

4. **Specify allowed tools**
```yaml
allowed-tools: [code_executor, file_read]  # ✅ Clear

allowed-tools: []  # ❌ Empty might cause issues
```

5. **Maintain version consistency**
```yaml
version: 1.0.0  # Major.Minor.Patch

# Bump when:
# Major: Breaking changes
# Minor: New features
# Patch: Bug fixes
```

---

## Part 3: Advanced Tool Patterns

### Tool: Long-Running Operation

For tasks that take > 10 seconds:

```python
class DataProcessingTool:
    """Process large dataset"""
    
    async def execute(self, **kwargs) -> Dict:
        dataset = kwargs['dataset']
        
        # Start async job
        job_id = str(uuid4())
        
        # Return immediately with job_id
        asyncio.create_task(self._process_background(job_id, dataset))
        
        return {
            "status": "processing",
            "job_id": job_id,
            "check_url": f"/api/v1/jobs/{job_id}"
        }
    
    async def _process_background(self, job_id: str, dataset):
        try:
            result = await process_data(dataset)
            JOBS[job_id] = {"status": "complete", "result": result}
        except Exception as e:
            JOBS[job_id] = {"status": "error", "error": str(e)}
```

Agent can check job status:
```python
# Agent: "Check status of job 123"
GET /api/v1/jobs/123
→ {"status": "complete", "result": {...}}
```

### Tool: Streaming Output

For tools that need output as they process:

```python
class StreamingSearchTool:
    """Search with streaming results"""
    
    async def stream_execute(self, query: str):
        """Yields results as they arrive"""
        async for result in self._search_stream(query):
            yield {
                "result": result,
                "timestamp": datetime.now().isoformat()
            }
    
    async def _search_stream(self, query: str):
        async for chunk in search_api.stream(query):
            yield parse_result(chunk)
```

### Tool Dependency Chain

When tools depend on each other:

```python
class MultiStepTool:
    """Illustrates tool composition"""
    
    async def execute(self, **kwargs):
        # Step 1: Fetch
        data = await self.fetch_tool.execute(url=kwargs['url'])
        
        # Step 2: Parse
        parsed = await self.parse_tool.execute(content=data['content'])
        
        # Step 3: Transform
        result = await self.transform_tool.execute(data=parsed)
        
        return result
```

In agent context, system can:
- Chain tools in parallel if independent
- Chain in sequence if dependent
- Show partial results

---

## Part 4: Advanced Skill Patterns

### Skill: With Code Examples

```markdown
---
name: rest-api-design
version: 1.0.0
---

# REST API Design Best Practices

## Correct Status Codes

| Scenario | Status | Example |
|----------|--------|---------|
| Success | 200 | GET /users |
| Created | 201 | POST /users |
| No Content | 204 | DELETE /users/1 |
| Bad Input | 400 | POST invalid data |
| Unauthorized | 401 | No auth token |
| Forbidden | 403 | Auth but no permission |
| Not Found | 404 | GET /users/999 |
| Conflict | 409 | Duplicate resource |

## Endpoint Patterns

```rest
GET    /api/v1/users            # List
GET    /api/v1/users/123        # Get one
POST   /api/v1/users            # Create
PATCH  /api/v1/users/123        # Update
DELETE /api/v1/users/123        # Delete

# Nested resources
GET    /api/v1/users/123/posts  # User's posts
POST   /api/v1/users/123/posts  # Create post for user
```

## Request/Response

```json
// Request
{
  "name": "John",
  "email": "john@example.com"
}

// Response (201 Created)
{
  "id": "user_123",
  "name": "John",
  "email": "john@example.com",
  "created_at": "2025-04-15T10:30:00Z"
}
```
```

### Skill: Multi-Tool Example

```markdown
---
name: data-analysis-workflow
description: Complete data analysis workflow
tags: [data, analysis, visualization, pandas, matplotlib]
triggers: [analyze data, dataset, visualization, statistics]
allowed-tools: [code_executor, file_read, file_write, visualization_tool]
---

# Data Analysis Workflow

## Complete Flow

1. **Load Data**
   - Read CSV/JSON
   - Validate schema
   - Handle missing values

2. **Explore**
   - Basic stats
   - Distributions
   - Correlations

3. **Analyze**
   - Grouping & aggregation
   - Trends
   - Anomalies

4. **Visualize**
   - Charts & graphs
   - Export plots

## Example

```python
import pandas as pd
import matplotlib.pyplot as plt

# Load
df = pd.read_csv('data.csv')

# Explore
print(df.describe())
print(df.isnull().sum())

# Analyze
by_category = df.groupby('category')['value'].mean()

# Visualize
plt.plot(by_category)
plt.savefig('analysis.png')
```

## Tools Used

- **code_executor** - Run analysis
- **file_read** - Load data
- **visualization_tool** - Create charts
```

---

## Part 5: Integration Examples

### Example 1: Tool + Skill Integration

```markdown
Scenario: User asks "I need to scrape data and clean it"

1. Agent sees request
2. System searches skills
   → Finds "web-scraping" skill
   → Finds "data-cleaning" skill
3. System injects both skills
4. Agent reads patterns and best practices
5. Agent crafts orchestration:
   - First use web_search_tool or web_scrape_tool
   - Then use python code for cleaning
   - Final output as clean CSV
```

### Example 2: Skill Updates Tool Behavior

```python
# Example: The "REST-API-Design" skill
# Makes the API tool smarter because:

# Without skill:
POST /api/users
Body: {"name": "John"}
→ Returns 200 (incorrect, should be 201)

# With skill:
POST /api/users
Body: {"name": "John"}
→ Agent knows to use 201 for creation
→ Returns 201 (correct!)
```

---

## Testing Your Tool

```python
# test_web_search_tool.py
import pytest
from tools.web_search_tool import WebSearchTool

@pytest.mark.asyncio
async def test_web_search_basic():
    tool = WebSearchTool()
    result = await tool.execute(query="python", num_results=5)
    
    assert result['status'] == 'success'
    assert len(result['results']) <= 5
    assert 'total_found' in result

@pytest.mark.asyncio
async def test_web_search_validation():
    tool = WebSearchTool()
    
    # Should fail with missing required field
    with pytest.raises(Exception):
        await tool.execute(num_results=5)  # Missing 'query'

@pytest.mark.asyncio
async def test_web_search_limits():
    tool = WebSearchTool()
    
    # Should enforce num_results limit
    result = await tool.execute(query="test", num_results=100)
    assert len(result['results']) <= 20  # Max is 20
```

Run tests:
```bash
pytest test_web_search_tool.py -v
```

---

## Packaging and Distribution

### For Open Source

Create `pyproject.toml`:
```toml
[build-system]
requires = ["setuptools>=45", "wheel"]

[project]
name = "omnix-tool-web-search"
version = "1.0.0"
description = "Web search tool for Omnix"
authors = [{name = "Your Name", email = "you@example.com"}]
requires-python = ">=3.11"
dependencies = ["httpx>=0.24.0"]

[project.urls]
Repository = "https://github.com/you/omnix-tool-web-search"
```

Build and upload:
```bash
python -m build
python -m twine upload dist/*
```

### For Private Use

Just place in tools/ directory:
```
tools/
├── my_custom_tool.py  # Discovered automatically
└── another_tool.py
```

---

## Troubleshooting

### Tool Not Being Called

1. Check spelling: `"web_search"` vs `"web_Search"`
2. Check schema validation - does input match?
3. Enable debugging: `LOG_LEVEL=DEBUG`
4. Check allowed-tools in skill

### Skill Not Injecting

1. Check SKILL.md location: `skills/*/SKILL.md`
2. Check YAML frontmatter syntax
3. Run discovery: `GET /api/v1/skills/discover`
4. Check triggers match request

### Performance Issues

1. Add caching to tool
2. Implement pagination for large results
3. Set max_tokens limit
4. Add timeout protection

---

## Resources

- **Agent Core** - See `agent_core.py` for execution
- **Memory System** - See `advanced_memory.py` for context
- **Extension System** - See `extension_system.py` for hooks
- **Full Documentation** - See `GOD_LEVEL.md`

---

**Build powerful tools and skills.** 🚀

Ready to extend Omnix with your expertise!

*Last Updated: April 2025*
