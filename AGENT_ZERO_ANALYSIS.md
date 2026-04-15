# Agent Zero Technical Analysis
## Comprehensive Code-Level Architecture Review

---

## 1. CORE AGENT ARCHITECTURE

### Agent.py Main Loop Structure

Agent Zero implements an **async message loop** (`monologue()`) that runs until the agent produces a `break_loop` response:

```python
# Key loop structure from agent.py
while True:
    self.loop_data = LoopData(user_message=self.last_user_message)
    
    # Pre-loop extensions
    await extension.call_extensions_async("monologue_start", self, loop_data=self.loop_data)
    
    # Build prompt from system + history
    prompt = await self.prepare_prompt(loop_data=self.loop_data)
    
    # Call LLM with streaming callbacks
    agent_response, _reasoning = await self.call_chat_model(
        messages=prompt,
        response_callback=stream_callback,
        reasoning_callback=reasoning_callback,
    )
    
    # Process tools requested in response (if any)
    tools_result = await self.process_tools(agent_response)
    if tools_result:  # break_loop=True
        return tools_result
```

### JSON Request/Response Structure

Agent Zero uses **dirty JSON parsing** for robustness:

```python
# Tool request structure expected from LLM
{
    "tool_name": "string",              # or "tool" (backwards compat)
    "tool_args": {...}                  # or "args" (backwards compat)
}

# Optional tool method syntax
{
    "tool_name": "search:query",        # split on ":" to get method
    "tool_args": {"q": "..."}
}
```

### Tool Calling Mechanism

**Extract & Parse** (`helpers/extract_tools.py`):
```python
def extract_json_root_string(content: str) -> str | None:
    """Extracts first valid JSON object from streamed content"""
    start = content.find("{")
    if start == -1:
        return None
    
    parser = DirtyJson()
    try:
        parser.parse(content[start:])
    except Exception:
        return None
    
    if not parser.completed:
        return None
    
    return content[start : start + parser.index]  # Return complete JSON
```

**Validate** (`agent.py`):
```python
async def validate_tool_request(self, tool_request: Any):
    if not isinstance(tool_request, dict):
        raise ValueError("Tool request must be a dictionary")
    if not tool_request.get("tool_name") or not isinstance(tool_request.get("tool_name"), str):
        raise ValueError("Tool request must have a tool_name (type string) field")
    if "tool_args" not in tool_request or not isinstance(tool_request.get("tool_args"), dict):
        raise ValueError("Tool request must have a tool_args (type dictionary) field")
```

**Execute**:
```python
# From process_tools method
tool = self.get_tool(name=tool_name, method=tool_method, args=tool_args, message=msg)

if tool:
    self.loop_data.current_tool = tool
    try:
        await tool.before_execution(**tool_args)
        await extension.call_extensions_async("tool_execute_before", self, tool_args=tool_args, tool_name=tool_name)
        
        response = await tool.execute(**tool_args)
        
        await extension.call_extensions_async("tool_execute_after", self, response=response, tool_name=tool_name)
        await tool.after_execution(response)
        
        if response.break_loop:
            return response.message
    finally:
        self.loop_data.current_tool = None
```

### Streaming Response Handling

Agent Zero streams responses and **extracts JSON on-the-fly**:

```python
async def stream_callback(chunk: str, full: str):
    nonlocal last_response_stream_full
    
    # Try to extract JSON from stream
    snapshot = extract_tools.extract_json_root_string(full)
    if snapshot:
        parsed_snapshot = extract_tools.json_parse_dirty(snapshot)
        if parsed_snapshot is not None:
            try:
                await self.validate_tool_request(parsed_snapshot)
            except Exception:
                pass
            else:
                # Valid tool request detected mid-stream!
                previous_full = last_response_stream_full
                stream_data["full"] = snapshot
                if snapshot.startswith(previous_full):
                    stream_data["chunk"] = snapshot[len(previous_full):]
                else:
                    stream_data["chunk"] = snapshot
                stop_response = snapshot  # Signal to stop waiting for more
```

**Extension Hook System** during streaming:
```python
await extension.call_extensions_async(
    "response_stream_chunk",
    self,
    loop_data=self.loop_data,
    stream_data=stream_data,  # Extensions can modify stream_data
)
```

---

## 2. TOOL SYSTEM

### Tool Base Class Definition

```python
# From helpers/tool.py
@dataclass
class Response:
    message: str
    break_loop: bool
    additional: dict[str, Any] | None = None

class Tool:
    def __init__(self, agent: Agent, name: str, method: str | None, 
                 args: dict[str, str], message: str, loop_data: LoopData | None, **kwargs):
        self.agent = agent
        self.name = name
        self.method = method  # For "tool_name:method" syntax
        self.args = args
        self.loop_data = loop_data
        self.message = message
        self.progress: str = ""
    
    @abstractmethod
    async def execute(self, **kwargs) -> Response:
        pass
    
    async def set_progress(self, content: str | None):
        # Allows tool to report progress to UI
        ctx = {"content": content or ""}
        await call_extensions_async("tool_output_update", self.agent, ctx=ctx)
        self.progress = ctx["content"]
```

### Tool Validation & Execution Pipeline

**Discovery** (`agent.py`):
```python
def get_tool(self, name: str, method: str | None, args: dict, message: str, 
             loop_data: LoopData | None, **kwargs):
    from tools.unknown import Unknown
    from helpers.tool import Tool
    
    classes = []
    
    # Search for tools in agent's folder hierarchy
    paths = subagents.get_paths(self, "tools", name + ".py")
    
    for path in paths:
        try:
            classes = extract_tools.load_classes_from_file(path, Tool)
            break
        except Exception:
            continue
    
    tool_class = classes[0] if classes else Unknown
    return tool_class(agent=self, name=name, method=method, args=args, 
                      message=message, loop_data=loop_data, **kwargs)
```

**MCP First, Local Fallback**:
```python
# Try getting tool from MCP first
try:
    import helpers.mcp_handler as mcp_helper
    
    mcp_tool_candidate = mcp_helper.MCPConfig.get_instance().get_tool(self, tool_name)
    if mcp_tool_candidate:
        tool = mcp_tool_candidate
except ImportError:
    pass

# Fallback to local get_tool if MCP tool was not found
if not tool:
    tool = self.get_tool(name=tool_name, method=tool_method, args=tool_args, 
                        message=msg, loop_data=self.loop_data)
```

### Tool Execution Hooks

```python
async def before_execution(self, **kwargs):
    PrintStyle(font_color="#1B4F72", padding=True, background_color="white", bold=True).print(
        f"{self.agent.agent_name}: Using tool '{self.name}'"
    )
    self.log = self.get_log_object()
    
    # Display arguments nicely
    if self.args and isinstance(self.args, dict):
        for key, value in self.args.items():
            PrintStyle(font_color="#85C1E9", bold=True).stream(self.nice_key(key) + ": ")
            PrintStyle(font_color="#85C1E9", padding=isinstance(value, str) and "\n" in value).stream(str(value))
            PrintStyle().print()

async def after_execution(self, response: Response, **kwargs):
    text = sanitize_string(response.message.strip())
    self.agent.hist_add_tool_result(self.name, text, id=self.log.id, **(response.additional or {}))
    PrintStyle(font_color="#1B4F72", background_color="white", padding=True, bold=True).print(
        f"{self.agent.agent_name}: Response from tool '{self.name}'"
    )
    PrintStyle(font_color="#85C1E9").print(text)
    self.log.update(content=text)
```

---

## 3. PROMPT SYSTEM

### System Prompt Architecture

Agent Zero's entire behavior is defined through **extensible prompt files** in `prompts/` directory:

```
prompts/
├── default/
│   ├── agent.system.md          # Main system prompt (extensible)
│   ├── fw.user_message.md       # User message template
│   ├── fw.ai_response.md        # AI response template
│   ├── fw.intervention.md       # User intervention template
│   ├── fw.msg_misformat.md      # Tool format error message
│   ├── fw.msg_repeat.md         # Repeat detection message
│   ├── fw.msg_nudge.md          # Nudge message
│   └── fw.topic_summary.md      # History compression summary
├── agents/
│   └── [agent-name]/
│       └── [custom prompts]     # Agent-specific overrides
└── usr/
    └── agents/
        └── [custom agent]/
            └── [user prompts]   # User overrides
```

### Prompt Loading & Extension System

```python
def read_prompt(self, file: str, **kwargs) -> str:
    dirs = subagents.get_paths(self, "prompts")  # Search path priority
    
    prompt = files.read_prompt_file(file, _directories=dirs, _agent=self, **kwargs)
    
    # Remove code fences if JSON template
    if files.is_full_json_template(prompt):
        prompt = files.remove_code_fences(prompt)
    
    return prompt

def parse_prompt(self, _prompt_file: str, **kwargs):
    dirs = subagents.get_paths(self, "prompts")
    
    # Parse template with variable substitution
    prompt = files.parse_file(_prompt_file, _directories=dirs, _agent=self, **kwargs)
    
    return prompt
```

### System Prompt Assembly

```python
async def get_system_prompt(self, loop_data: LoopData) -> list[str]:
    system_prompt: list[str] = []
    
    # Extensions build system prompt incrementally
    await extension.call_extensions_async(
        "system_prompt", self,
        system_prompt=system_prompt,  # List that extensions append to
        loop_data=loop_data
    )
    
    return system_prompt
```

### Full Prompt Construction

```python
async def prepare_prompt(self, loop_data: LoopData) -> list[BaseMessage]:
    # 1. Get system prompt (extensible)
    loop_data.system = await self.get_system_prompt(self.loop_data)
    loop_data.history_output = self.history.output()
    
    # 2. Allow extensions to modify prompts
    await extension.call_extensions_async("message_loop_prompts_after", self, loop_data=loop_data)
    
    # 3. Concatenate components
    system_text = "\n\n".join(loop_data.system)
    
    # 4. Add extras (temporary context, persistent context)
    extras = history.Message(False, content=self.read_prompt(
        "agent.context.extras.md",
        extras=dirty_json.stringify({
            **loop_data.extras_persistent,
            **loop_data.extras_temporary
        })
    )).output()
    
    # 5. Convert to LangChain format
    history_langchain: list[BaseMessage] = history.output_langchain(
        loop_data.history_output + extras
    )
    
    # 6. Build final prompt
    full_prompt: list[BaseMessage] = [
        SystemMessage(content=system_text),
        *history_langchain,
    ]
    
    return full_prompt
```

---

## 4. MEMORY SYSTEM

### Three-Tier Memory Hierarchy

Agent Zero implements sophisticated memory compression:

```
History (hierarchical)
├── Bulks (oldest, compressed summaries)
│   └── Topics (summarized)
├── Topics (older topics, still individual messages)
│   └── Messages (individual messages)
└── Current Topic (active conversation)
    └── Messages (current exchange)
```

### Memory Data Structures

```python
@dataclass
class Message:
    id: str
    ai: bool  # True = assistant, False = user
    content: MessageContent  # Can be dict, list, or string
    summary: str = ""  # Compressed version
    tokens: int = 0

class Topic:
    history: "History"
    summary: str = ""
    messages: list[Message] = []  # Uncompressed messages
    
    async def summarize(self):
        self.summary = await self.summarize_messages(self.messages)

class Bulk:
    history: "History"
    summary: str = ""
    records: list[Record] = []  # Contains Topics/Messages

class History:
    counter: int = 0
    bulks: list[Bulk] = []      # Oldest, most compressed
    topics: list[Topic] = []    # Medium, still detailed
    current: Topic              # Newest, full detail
```

### Compressed Memory Types

**Raw Messages** (with preview):
```python
{
    "raw_content": [...],  # Actual content list
    "preview": "Message content preview"  # Shown to agent instead of full raw
}
```

**Embedded Data Trimming** (vision/images):
```python
def _trim_embeds_in_record(self, record: Record, embeds_count: int, max_embeds: int):
    if isinstance(record.content, dict) and "raw_content" in record.content:
        embeds_in_message = sum(1 for item in record.content["raw_content"] 
                               if item.get("type") == "image_url")
        if embeds_count + embeds_in_message > max_embeds:
            record.set_summary("embedded data removed")
            return embeds_count + embeds_in_message, embeds_in_message
```

### Compression Algorithm

```python
async def compress(self):
    # Ratios define how much of context window each section gets
    CURRENT_TOPIC_RATIO = 0.5      # 50% for current conversation
    HISTORY_TOPIC_RATIO = 0.3      # 30% for older topics
    HISTORY_BULK_RATIO = 0.2       # 20% for ancient bulk

    target = total * 0.8  # Aim for 80% of limit
    
    while (curr + hist + bulk) > limit:
        ratios = [
            (curr, CURRENT_TOPIC_RATIO, "current_topic"),
            (hist, HISTORY_TOPIC_RATIO, "history_topic"),
            (bulk, HISTORY_BULK_RATIO, "history_bulk"),
        ]
        # Sort by "over ratio" - which one is most over-budget?
        ratios = sorted(ratios, key=lambda x: (x[0] / target) / x[1], reverse=True)
        
        for ratio in ratios:
            if ratio[0] > ratio[1] * target:  # Over budget?
                # Compress this section and break
                if ratio[2] == "current_topic":
                    compressed = await self.current.compress()
                elif ratio[2] == "history_topic":
                    compressed = await self.compress_topics()
                else:
                    compressed = await self.compress_bulks()
```

### Compression Strategies (in order)

1. **Large Message Compression**: Truncate very large individual messages
2. **Attention Window Compression**: Summarize middle messages in a topic
3. **Topic Merging**: Move old topics into compressed bulks
4. **Bulk Merging**: Merge old bulks together

### Knowledge/Skill Loading into Memory

```python
def load_skill_for_agent(skill_name: str, agent: Agent | None = None) -> str:
    """Load skill and format it as a complete string for agent context"""
    skill = find_skill(skill_name, agent=agent, include_content=True)
    
    # Format: name, description, version, content (markdown body)
    # Gets added to agent's extras_persistent for persistent access
```

---

## 5. MULTI-AGENT COORDINATION

### Parent-Child Agent Relationships

```python
class Agent:
    DATA_NAME_SUPERIOR = "_superior"
    DATA_NAME_SUBORDINATE = "_subordinate"  # Can have multiple? depends on impl
    
    def __init__(self, number: int, config: AgentConfig, context: AgentContext | None = None):
        self.number = number
        self.agent_name = f"A{self.number}"
        self.history = history.History(self)
        self.data: dict[str, Any] = {}  # Free data object for storing relationships
```

### Agent Spawning

Agents are created with number incrementation:

```python
# From agent context
self.agent0 = Agent(0, self.config, self)  # Main agent (A0)

# Subordinate agents created on demand for subtasks
Agent(1, self.config, context)  # A1 (subordinate to A0)
Agent(2, self.config, context)  # A2 (subordinate to A1)
```

### Communication Protocol

```python
# Subordinate reports back to superior
class AgentContext:
    async def _process_chain(self, agent: "Agent", msg: "UserMessage|str", user=True):
        try:
            # Add message to subordinate's history
            msg_template = (
                agent.hist_add_user_message(msg) if user
                else agent.hist_add_tool_result(tool_name="call_subordinate", tool_result=msg)
            )
            
            # Run subordinate's monologue
            response = await agent.monologue()
            
            # Call superior if exists
            superior = agent.data.get(Agent.DATA_NAME_SUPERIOR, None)
            if superior:
                response = await self._process_chain(superior, response, False)
        
        # call end of process extensions
        await extension.call_extensions_async("process_chain_end", agent=self.get_agent(), data={})
        return response
```

### Intervention & Communication

```python
def communicate(self, msg: "UserMessage", broadcast_level: int = 1):
    self.paused = False  # unpause if paused
    
    current_agent = self.get_agent()
    
    if self.task and self.task.is_alive():
        # Set intervention messages to agent(s):
        intervention_agent = current_agent
        while intervention_agent and broadcast_level != 0:
            intervention_agent.intervention = msg  # Queue message
            broadcast_level -= 1
            intervention_agent = intervention_agent.data.get(Agent.DATA_NAME_SUPERIOR, None)
```

### Multi-Agent Path Resolution

Agents can have custom prompts, tools, and skills based on hierarchy:

```python
def get_paths(agent: "Agent|None", *subpaths, include_project: bool = True,
              include_user: bool = True, include_default: bool = True,
              include_plugins: bool = True) -> list[str]:
    """Returns list of file paths for agent and subpaths in priority order:
    project/agents/, project/, usr/agents/, plugin agents/, agents/, usr/, plugins/, default.
    """
    paths: list[str] = []
    profile_name = agent.config.profile if agent and agent.config.profile else ""
    
    if include_project and agent:
        project_name = projects.get_context_project_name(agent.context) or ""
        
        if project_name and profile_name:
            # project/agents/<profile-name>/...
            project_agent_dir = projects.get_project_meta(project_name, "agents", profile_name)
            if files.exists(project_agent_dir, *subpaths):
                paths.append(files.get_abs_path(project_agent_dir, *subpaths))
    
    # ... continues with plugin paths, user paths, default paths
    
    return paths
```

---

## 6. SKILL SYSTEM & SKILL.md STANDARD

### SKILL.md Format (Open Standard)

```markdown
---
name: example-skill
description: What this skill does
version: 1.0.0
author: Author Name
tags:
  - tag1
  - tag2
triggers:
  - trigger phrase 1
  - trigger phrase 2
allowed-tools:
  - tool_name_1
  - tool_name_2
compatibility: Claude Code, Cursor, GitHub Copilot
license: MIT
---

# Skill Implementation

Markdown content here describes how to use/implement the skill.
```

### Skill Discovery

```python
def discover_skill_md_files(root: Path) -> List[Path]:
    """Recursively discover SKILL.md files under root"""
    if not root.exists():
        return []
    
    results: List[Path] = []
    for p in root.rglob("SKILL.md"):  # Find all SKILL.md files
        try:
            if not p.is_file():
                continue
            if _is_hidden_path(p.relative_to(root)):  # Skip hidden folders
                continue
            results.append(p)
        except Exception:
            if p.is_file() and ".git" not in str(p):
                results.append(p)
    
    results.sort(key=lambda x: str(x))
    return results
```

### Skill Parsing

```python
def skill_from_markdown(skill_md_path: Path, include_content: bool = False,
                       validate: bool = True) -> Optional[Skill]:
    text = _read_text(skill_md_path)
    
    # Split YAML frontmatter from body
    fm, body, fm_errors = split_frontmatter(text)
    if fm_errors:
        return None
    
    skill_dir = Path(files.normalize_a0_path(str(skill_md_path.parent)))
    
    # Parse frontmatter fields with fallbacks
    name = str(fm.get("name") or fm.get("skill") or "").strip()
    description = str(fm.get("description") or fm.get("when_to_use") or fm.get("summary") or "").strip()
    triggers = _coerce_list(fm.get("triggers") or fm.get("trigger_patterns") or fm.get("trigger"))
    tags = _coerce_list(fm.get("tags") or fm.get("tag"))
    allowed_tools = _coerce_list(fm.get("allowed-tools") or fm.get("allowed_tools"))
    
    skill = Skill(
        name=name,
        description=description,
        path=skill_dir,
        skill_md_path=skill_md_path,
        version=str(fm.get("version") or "").strip(),
        author=str(fm.get("author") or "").strip(),
        tags=tags,
        triggers=triggers,
        allowed_tools=allowed_tools,
        license=str(fm.get("license") or "").strip(),
        metadata=fm.get("metadata", {}),
        raw_frontmatter=fm if include_content else {},
        content=body if include_content else "",  # Markdown body
    )
    
    if validate:
        issues = validate_skill(skill)
        if issues:
            return None
    
    return skill
```

### Dynamic Skill Loading

```python
def list_skills(agent: Agent | None = None, include_content: bool = False) -> List[Skill]:
    """List skills, optionally filtered by agent scope"""
    skills: List[Skill] = []
    
    roots = get_skill_roots(agent)  # Respects project/agent hierarchy
    
    for root in roots:
        for skill_md in discover_skill_md_files(Path(root)):
            s = skill_from_markdown(skill_md, include_content=include_content)
            if s:
                skills.append(s)
    
    # Dedupe by normalized name (earlier wins = priority)
    if agent:
        by_name: Dict[str, Skill] = {}
        for s in skills:
            key = _normalize_name(s.name) or _normalize_name(s.path.name)
            if key and key not in by_name:
                by_name[key] = s
        return list(by_name.values())
    
    return skills

def search_skills(query: str, limit: int = 25, agent: Agent | None = None) -> List[Skill]:
    """Search skills by name, description, tags, triggers"""
    q = (query or "").strip().lower()
    if not q:
        return []
    
    candidates = list_skills(agent)
    scored: List[Tuple[int, Skill]] = []
    
    for s in candidates:
        score = 0
        if q == s.name.lower():
            score += 10
        if q in s.name.lower():
            score += 6
        if q in (s.description or "").lower():
            score += 4
        if any(q in tag.lower() for tag in s.tags):
            score += 3
        if any(q in trigger.lower() for trigger in s.triggers):
            score += 8
        
        if score > 0:
            scored.append((score, s))
    
    scored.sort(key=lambda pair: (-pair[0], pair[1].name))
    return [s for _score, s in scored[:limit]]
```

### Skill Loading into Agent Context

```python
def load_skill_for_agent(skill_name: str, agent: Agent | None = None) -> str:
    """Load skill and format as complete string for agent context"""
    skill = find_skill(skill_name, agent=agent, include_content=True)
    if not skill:
        return f"Error: skill '{skill_name}' not found"
    
    # Format skill information for agent
    lines = [f"Skill: {skill.name}", f"Path: {runtime_path}"]
    
    # Metadata
    metadata = [
        ("Version", skill.version),
        ("Author", skill.author),
        ("License", skill.license),
        ("Compatibility", skill.compatibility),
        ("Tags", ", ".join(skill.tags) if skill.tags else None),
        ("Allowed tools", ", ".join(skill.allowed_tools) if skill.allowed_tools else None),
        ("Triggers", ", ".join(skill.triggers) if skill.triggers else None),
    ]
    lines.extend(f"{label}: {value}" for label, value in metadata if value)
    
    if skill.description:
        lines.extend(["", "Description:", skill.description.strip()])
    
    lines.extend(["", "Content (SKILL.md body):", skill.content.strip() or "(empty)"])
    
    # File tree
    files_tree = _get_skill_files(skill.path)
    if files_tree:
        lines.append("Files (use skills_tool method=read_file to open):")
        lines.append(files_tree)
    
    return "\n".join(lines)
```

---

## 7. PLUGIN ARCHITECTURE

### Extension System (@extensible Decorator)

```python
def extensible(func):
    """Make a function emit two implicit extension points around its execution"""
    
    def _prepare_inputs(args, kwargs):
        module_name = getattr(func, "__module__", "")
        qual_name = getattr(func, "__qualname__", "")
        
        module_parts = [part for part in module_name.split(".") if part]
        qual_parts = [part for part in qual_name.split(".") if part and part != "<locals>"]
        
        base_path = os.path.join("_functions", *module_parts, *qual_parts)
        start_point = os.path.join(base_path, "start")
        end_point = os.path.join(base_path, "end")
        
        agent = _get_agent(args, kwargs)
        
        data = {
            "args": args,
            "kwargs": kwargs,
            "result": _UNSET,
            "exception": None,
        }
        
        return start_point, end_point, agent, data
    
    async def _run_async(*args, **kwargs):
        prepared = _prepare_inputs(args, kwargs)
        if prepared is None:
            return await func(*args, **kwargs)
        
        start_point, end_point, agent, data = prepared
        
        # Call pre-extensions
        await call_extensions_async(start_point, agent=agent, data=data)
        
        # Call original if not overridden
        if (result := _process_result(data)) is _UNSET:
            _call_original(data)
            try:
                data["result"] = await data["result"]
            except Exception as e:
                data["exception"] = e
        
        # Call post-extensions
        await call_extensions_async(end_point, agent=agent, data=data)
        
        result = _process_result(data)
        return None if result is _UNSET else result
    
    return wraps(func)(_run_async) if inspect.iscoroutinefunction(func) else _run_sync
```

### Extension Points

Pre-defined extension points in agent.py:

```python
# Lifecycle
"monologue_start"           # Beginning of message loop
"monologue_end"             # End of message loop
"message_loop_start"        # Start of each iteration
"message_loop_end"          # End of each iteration
"process_chain_end"         # Multi-agent chain complete

# Prompts
"message_loop_prompts_before"  # Before prompt assembly
"message_loop_prompts_after"   # After prompt assembly
"system_prompt"                # Build system prompt

# LLM Calls
"chat_model_call_before"    # Before LLM call
"chat_model_call_after"     # After LLM call
"util_model_call_before"    # Before utility model call
"util_model_call_after"     # After utility model call

# Streaming
"reasoning_stream"          # Reasoning output chunk
"reasoning_stream_chunk"    # Custom reasoning processing
"reasoning_stream_end"      # Reasoning stream complete
"response_stream"           # Response output chunk
"response_stream_chunk"     # Custom response processing
"response_stream_end"       # Response stream complete

# Tool Execution
"tool_execute_before"       # Before tool.execute()
"tool_execute_after"        # After tool.execute()

# History
"hist_add_before"           # Before message added to history
"hist_add_tool_result"      # Tool result format customization
```

### Plugin Discovery & Loading

```python
def _get_extension_classes(extension_point: str, agent: "Agent"|None = None) -> list[Type[Extension]]:
    # Search for extension folders in all agent's paths
    paths = subagents.get_paths(agent, "extensions/python", extension_point)
    
    # Load all extension classes from paths
    all_exts = [cls for path in paths for cls in _get_extensions(path)]
    
    # Merge: first occurrence wins (priority override)
    unique = {}
    for cls in all_exts:
        file = _get_file_from_module(cls.__module__)
        if file not in unique:
            unique[file] = cls
    
    classes = sorted(unique.values(), key=lambda cls: _get_file_from_module(cls.__module__))
    return classes
```

### Extension Implementation

```python
class Extension:
    def __init__(self, agent: "Agent|None", **kwargs):
        self.agent: "Agent|None" = agent
        self.kwargs = kwargs
    
    @abstractmethod
    def execute(self, **kwargs) -> None | Awaitable[None]:
        pass

# Example custom extension
class CustomExtension(Extension):
    def execute(self, **kwargs) -> None | Awaitable[None]:
        # Modify stream_data, system_prompt, tool_args, etc.
        if "data" in kwargs:
            kwargs["data"]["result"] = modified_result  # Short-circuit
```

---

## 8. JSON RESPONSE FORMAT

### Exact Streaming Structure

Agent outputs JSON incrementally through streaming callbacks:

```python
async def stream_callback(chunk: str, full: str):
    nonlocal last_response_stream_full
    await self.handle_intervention()
    
    if chunk == full:
        printer.print("Response: ")  # start of response marker
    
    # Pass chunk and full data to extensions for processing
    stream_data = {"chunk": chunk, "full": full}
    
    # Try to extract JSON from accumulated full response
    snapshot = extract_tools.extract_json_root_string(full)
    if snapshot:
        parsed_snapshot = extract_tools.json_parse_dirty(snapshot)
        if parsed_snapshot is not None:
            try:
                await self.validate_tool_request(parsed_snapshot)
            except Exception:
                pass
            else:
                # Valid JSON tool request found!
                previous_full = last_response_stream_full
                stream_data["full"] = snapshot
                if snapshot.startswith(previous_full):
                    stream_data["chunk"] = snapshot[len(previous_full):]
                else:
                    stream_data["chunk"] = snapshot
                stop_response = snapshot  # Signal loop to stop
```

### Tool Response JSON Schema

**Expected from LLM:**
```json
{
    "tool_name": "search",
    "tool_args": {
        "query": "search term"
    }
}
```

**Alternative syntax (for method calls):**
```json
{
    "tool_name": "database:query",
    "tool_args": {
        "sql": "SELECT * FROM users"
    }
}
```

**Tool Response from Tool class:**
```python
@dataclass
class Response:
    message: str                              # Text result
    break_loop: bool                          # True = finish agent loop
    additional: dict[str, Any] | None = None  # Extra metadata
```

### LangChain Message Format (Internal)

```python
from langchain_core.messages import BaseMessage, HumanMessage, SystemMessage, AIMessage

# System message
SystemMessage(content="You are an AI assistant...")

# User message
HumanMessage(content="User's question")

# AI message
AIMessage(content="Agent's response")

# Tool message (for tool results)
ToolMessage(content="Tool output", tool_call_id="...")
```

---

## 9. ERROR HANDLING & VALIDATION

### Tool Argument Validation

```python
async def validate_tool_request(self, tool_request: Any):
    # Must be dict
    if not isinstance(tool_request, dict):
        raise ValueError("Tool request must be a dictionary")
    
    # Must have tool_name field (string)
    if not tool_request.get("tool_name") or not isinstance(tool_request.get("tool_name"), str):
        raise ValueError("Tool request must have a tool_name (type string) field")
    
    # Must have tool_args field (dict)
    if "tool_args" not in tool_request or not isinstance(tool_request.get("tool_args"), dict):
        raise ValueError("Tool request must have a tool_args (type dictionary) field")
```

### Error Recovery

```python
# From process_tools
else:
    error_detail = f"Tool '{raw_tool_name}' not found or could not be initialized."
    wmsg = self.hist_add_warning(error_detail)
    PrintStyle(font_color="red", padding=True).print(error_detail)
    self.context.log.log(
        type="warning",
        content=f"{self.agent_name}: {error_detail}",
        id=wmsg.id
    )
else:
    # No valid JSON found at all
    warning_msg_misformat = self.read_prompt("fw.msg_misformat.md")
    wmsg = self.hist_add_warning(warning_msg_misformat)
    PrintStyle(font_color="red", padding=True).print(warning_msg_misformat)
    self.context.log.log(
        type="warning",
        content=f"{self.agent_name}: Message misformat, no valid tool request found.",
        id=wmsg.id,
    )
```

### Exception Types

```python
class RepairableException(Exception):
    """An exception that can be surfaced to the LLM for potential self-repair"""
    pass

class InterventionException(Exception):
    """Raised on user intervention, skipping rest of message loop"""
    pass

class HandledException(Exception):
    """Wraps exceptions that have been handled by extensions"""
    pass
```

### Format Error Detection

```python
def extract_json_root_string(content: str) -> str | None:
    if not content or not isinstance(content, str):
        return None
    
    start = content.find("{")
    if start == -1:
        return None
    
    # Check if array comes before object
    first_array = content.find("[")
    if first_array != -1 and first_array < start:
        return None  # Tool request should be JSON object, not array
    
    parser = DirtyJson()
    try:
        parser.parse(content[start:])
    except Exception:
        return None  # Invalid JSON
    
    if not parser.completed:
        return None  # Incomplete JSON (still streaming)
    
    return content[start : start + parser.index]
```

### Rate Limiting & Backoff

```python
def get_rate_limiter(provider: str, name: str, requests: int, input: int, output: int) -> RateLimiter:
    key = f"{provider}\\{name}"
    rate_limiters[key] = limiter = rate_limiters.get(key, RateLimiter(seconds=60))
    limiter.limits["requests"] = requests or 0
    limiter.limits["input"] = input or 0
    limiter.limits["output"] = output or 0
    return limiter

async def apply_rate_limiter(model_config: ModelConfig | None, input_text: str,
                            rate_limiter_callback = None):
    if not model_config:
        return
    
    limiter = get_rate_limiter(
        model_config.provider,
        model_config.name,
        model_config.limit_requests,
        model_config.limit_input,
        model_config.limit_output,
    )
    
    limiter.add(input=approximate_tokens(input_text))
    limiter.add(requests=1)
    
    await limiter.wait(rate_limiter_callback)  # Blocks if limit exceeded
```

### Transient Error Detection

```python
def _is_transient_litellm_error(exc: Exception) -> bool:
    """Check if error is retriable (network/timeout vs permanent)"""
    status_code = getattr(exc, "status_code", None)
    
    if isinstance(status_code, int):
        if status_code in (408, 429, 500, 502, 503, 504):
            return True
        if status_code >= 500:  # 5xx errors
            return True
        return False
    
    # Fallback to exception types
    transient_types = (
        getattr(openai, "APITimeoutError", Exception),
        getattr(openai, "APIConnectionError", Exception),
        getattr(openai, "RateLimitError", Exception),
        getattr(openai, "APIError", Exception),
        getattr(openai, "InternalServerError", Exception),
        getattr(openai, "APIStatusError", Exception),
    )
    
    return isinstance(exc, transient_types)
```

### Retry Logic

```python
# In unified_call (LiteLLM wrapper)
max_retries: int = int(call_kwargs.pop("a0_retry_attempts", 2))
retry_delay_s: float = float(call_kwargs.pop("a0_retry_delay_seconds", 1.5))

attempt = 0
while True:
    got_any_chunk = False
    try:
        _completion = await acompletion(...)
        # ... handle response
        return result.response, result.reasoning
    except Exception as e:
        # Retry only if no chunks received AND error is transient AND attempts remain
        if got_any_chunk or not _is_transient_litellm_error(e) or attempt >= max_retries:
            raise
        attempt += 1
        await asyncio.sleep(retry_delay_s)  # Exponential backoff could be added
```

---

## 10. CRITICAL PATTERNS FOR PRODUCTION-GRADE IMPLEMENTATION

### 1. Dirty JSON Parsing (Forgiving)

```python
# Don't expect perfect JSON from LLMs
snapshot = extract_tools.extract_json_root_string(full)
if snapshot:
    parsed = extract_tools.json_parse_dirty(snapshot)  # Uses DirtyJson library
    if parsed is not None:
        # Use it
```

**Why**: LLMs often output malformed JSON with missing quotes, trailing commas, etc.

### 2. Streaming Extraction Mid-Response

```python
# Extract tool calls as soon as complete JSON appears in stream
# Don't wait for full response
stop_response = await response_callback(output["response_delta"], result.response)
if stop_response is not None:
    result.response = stop_response
    break  # Stop streaming immediately
```

**Why**: Saves latency - tool execution can start before response finishes streaming

### 3. Extension Hooks for Customization

```python
# Don't hard-code behavior - make it extensible
@extensible
async def get_system_prompt(self, loop_data: LoopData) -> list[str]:
    system_prompt: list[str] = []
    await extension.call_extensions_async("system_prompt", self, 
                                         system_prompt=system_prompt, loop_data=loop_data)
    return system_prompt
```

**Why**: Plugins can modify behavior without touching core code

### 4. Hierarchical Path Resolution

```python
# Support multiple inheritance levels: project > user > plugins > default
paths = subagents.get_paths(agent, "prompts", "tools", "skills")
# Returns highest-priority override first
```

**Why**: Allows project-specific, agent-specific, and default implementations

### 5. Memory Compression Algorithm

```python
# Compress memory intelligently without losing recent context
# Current topic (50%) > History topics (30%) > Ancient bulks (20%)
```

**Why**: Maintains context window efficiency while preserving immediate history

### 6. MCP Server Integration (Fallback Pattern)

```python
# Try MCP first for distributed tools
mcp_tool = mcp_helper.MCPConfig.get_instance().get_tool(self, tool_name)

# Fallback to local if not found
if not tool:
    tool = self.get_tool(name=tool_name, ...)
```

**Why**: Allows seamless integration with external tool servers

### 7. Rate Limiting by Model/Provider

```python
# Each provider/model combination has its own rate limiter
# Prevents hitting rate limits even with multiple parallel calls
limiter = get_rate_limiter(provider, name, requests_per_min, input_tokens, output_tokens)
await limiter.wait(callback)  # Blocks if needed
```

**Why**: Production systems must respect API quotas

### 8. Message Loop with Intervention Points

```python
# Allow human intervention at any point
while True:
    await self.handle_intervention()  # Check for user input
    # ... process tools ...
    await self.handle_intervention()  # Check again before returning
```

**Why**: Real-time user control - can stop, modify, or redirect agent

### 9. Tool Progress Reporting

```python
# Tools can report progress to UI without breaking execution
self.set_progress("Processing... 50%")
# UI updates in real-time
```

**Why**: Long-running tools can provide feedback

### 10. Skill System for Knowledge Injection

```python
# Dynamically load contextual knowledge (SKILL.md)
# Automatically included in system prompt when relevant
```

**Why**: Separates domain expertise from core agent logic

---

## IMPLEMENTATION RECOMMENDATIONS FOR OMNIX

### High Priority Patterns
1. **Dirty JSON extraction** - Robust tool calling
2. **Streaming callbacks** - Low-latency tool execution
3. **Extension hooks** - Customization without code changes
4. **History compression** - Context window efficiency
5. **Multi-agent coordination** - Subtask delegation

### Medium Priority
6. **MCP server integration** - External tools
7. **SKILL.md standard** - Knowledge modules
8. **Rate limiting** - API quota management
9. **Message loop intervention** - Human control

### Consider Later
10. **Plugin architecture** - For advanced extensibility once core is solid

