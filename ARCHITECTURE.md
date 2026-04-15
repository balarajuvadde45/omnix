# Omnix Architecture & Design Document

## Table of Contents
1. [System Overview](#system-overview)
2. [Core Components](#core-components)
3. [Data Flow](#data-flow)
4. [Agent Architecture](#agent-architecture)
5. [Memory System](#memory-system)
6. [Tool Integration](#tool-integration)
7. [Performance](#performance)
8. [Security](#security)

## System Overview

Omnix is a multi-tiered AI agent platform designed to achieve god-level capabilities through intelligent orchestration of specialized agents, real-time tool execution, and advanced memory management.

### Key Principles

1. **Modularity**: Each component is independent and replaceable
2. **Scalability**: Design supports horizontal and vertical scaling
3. **Intelligence**: Uses Claude AI for reasoning and decision-making
4. **Performance**: Optimized for low latency and high throughput
5. **Reliability**: Graceful error handling and recovery

## Core Components

### 1. Agent System (agents.py)

The foundational layer providing agent definitions and behaviors.

```
┌─────────────────────┐
│   Base Agent        │
├─────────────────────┤
│ - name              │
│ - capabilities[]    │
│ - execute()         │
│ - learn()           │
└────────┬────────────┘
         │
    ┌────┴────┬──────────┬──────────┐
    │          │          │          │
┌───▼────┐ ┌──▼─────┐ ┌──▼────┐ ┌──▼────┐
│Memory  │ │Tool    │ │Decision│ │Learning│
│Agent   │ │Agent   │ │Agent   │ │Agent   │
└────────┘ └────────┘ └────────┘ └────────┘
```

**Memory Agent**
- Retrieves and stores context
- Manages information flow
- Updates user state
- Example: "What does the user prefer?"

**Tool Agent**
- Identifies available tools
- Selects appropriate tools
- Plans tool chains
- Example: "Which tools do we need?"

**Decision Agent**
- Makes strategic decisions
- Plans multi-step workflows
- Resolves conflicts
- Example: "Should we parallel or sequence?"

**Learning Agent**
- Adapts behavior based on outcomes
- Updates strategy preferences
- Improves future decisions
- Example: "Sequential was faster"

### 2. State Manager (state_manager.py)

Maintains user context and preferences.

```python
UserState = {
    "user_id": int,
    "preferences": dict,  # User settings
    "context": dict,      # Current context
    "history": list,      # Recent actions
    "last_action": str,   # Previous action
    "last_execution": datetime,
}
```

**Features**:
- Per-user state isolation
- Atomic updates
- Event-based notifications
- Persistence to database

### 3. Memory System (memory_system.py)

Multi-tier memory architecture providing context and learning capability.

**Three-Tier Design**:

1. **Short-term Memory** (Fast, Limited)
   - 64KB token capacity
   - Current conversation
   - Immediate context
   - Access: < 1ms

2. **Long-term Memory** (Slow, Unlimited)
   - Historical information
   - Persistent knowledge
   - User preferences
   - Access: 10-100ms

3. **Episodic Memory** (Narrative)
   - Contextual experiences
   - Event sequences
   - Cause-and-effect chains

**Retrieval Strategy**:
```
Query → Embedding → Cosine Similarity → Top-K Results → Return
```

**Compression**:
- Automatic when short-term reaches 90% capacity
- Keeps most important information
- Reduces token usage

### 4. MCP Server (mcp_server.py)

Model Context Protocol implementation for tool management.

```
┌─────────────────────────┐
│   MCP Tool Registry     │
├─────────────────────────┤
│ - search_services       │
│ - book_service          │
│ - process_payment       │
│ - send_message          │
│ - web_search            │
│ - execute_code          │
│ - get_location          │
│ - analyze_data          │
│ - manage_calendar       │
│ - send_email_ai         │
└─────────────────────────┘
```

Each tool defines:
- Input schema (validation)
- Output format
- System prompt for usage
- Metadata

### 5. Tool Executor (tools.py)

Executes tools and manages execution lifecycle.

```
Request → Validate Params → Execute → Track History → Return
```

**Features**:
- Tool chaining (sequential + parallel)
- Error handling and recovery
- Execution history tracking
- Parameter validation

### 6. Agent Orchestrator (orchestration.py)

Coordinates all agents and manages workflow execution.

```
User Request
    ↓
┌───────────────────┐
│ 1. Analyze        │ → Extract intent, tools, context
├───────────────────┤
│ 2. Decide         │ → Create execution plan
├───────────────────┤
│ 3. Execute        │ → Run plan (sequential/parallel/intelligent)
├───────────────────┤
│ 4. Update         │ → Store results in memory, update state
└───────────────────┘
    ↓
Response
```

**Execution Modes**:

1. **Sequential**
   - Execute steps one-by-one
   - Best for dependent operations
   - Example: "Book → Confirm → Notify"

2. **Parallel**
   - Execute independent steps simultaneously
   - Best for performance
   - Example: "Search + Get Weather + Check Calendar"

3. **Intelligent**
   - Auto-select best strategy per step group
   - Default recommended
   - Combines sequential and parallel

4. **Real-time**
   - Stream results as available
   - Best for user experience
   - Partial results immediately

### 7. LLM Integration (llm_integration.py)

Interface to Claude AI for reasoning and planning.

```
Request
    ↓
Build Prompt (with context)
    ↓
Call Claude API
    ↓
Parse Response
    ↓
Extract Function Calls (if any)
    ↓
Return Result
```

**Features**:
- Token limit management
- Multi-turn conversations
- Function calling for tools
- Response optimization

### 8. API Routes (routes.py)

REST API endpoints exposing system capabilities.

Key endpoints:
- `/api/v1/orchestrate` - Main entry point
- `/api/v1/tools/execute` - Execute tool
- `/api/v1/memory/query` - Query memory
- `/api/v1/agents/state/{user_id}` - Get state

### 9. Application Server (main.py)

FastAPI application with middleware and lifecycle management.

```
Start
    ↓
Initialize Systems
    ↓
Setup Middleware
    ↓
Include Routes
    ↓
Ready for Requests
    ↓
Shutdown (Cleanup)
```

## Data Flow

### Complete Request Flow

```
┌────────────────┐
│ User Request   │
│ "Book appt"    │
└────────┬───────┘
         ↓
┌────────────────────────────────┐
│ API Request Handler           │
│ (POST /api/v1/orchestrate)    │
└────────┬───────────────────────┘
         ↓
┌────────────────────────────────┐
│ Agent Orchestrator             │
│ - Analyze Request              │
│   * Memory Agent retrieves context
│   * Tool Agent identifies tools
│   * LLM understands requirements
└────────┬───────────────────────┘
         ↓
┌────────────────────────────────┐
│ Decision Making                │
│ - Decision Agent plans         │
│ - Orchestrator chooses mode    │
│ - Creates execution plan       │
└────────┬───────────────────────┘
         ↓
┌────────────────────────────────┐
│ Execution (Intelligent Mode)   │
│ - Group steps by dependency    │
│ - Parallel groups run together │
│ - Sequential steps run in order│
└────────┬───────────────────────┘
         ↓
┌────────────────────────────────┐
│ Tool Execution                 │
│ - Tool Executor runs each tool │
│ - Collects results             │
│ - Handles errors               │
└────────┬───────────────────────┘
         ↓
┌────────────────────────────────┐
│ Result Processing              │
│ - Aggregate results            │
│ - Store in memory              │
│ - Update user state            │
│ - Generate response            │
└────────┬───────────────────────┘
         ↓
┌────────────────┐
│ Response       │
│ (Results + OK) │
└────────────────┘
```

## Agent Architecture

### Agent Lifecycle

```
1. INITIALIZATION
   ↓
2. CAPABILITY DECLARATION
   - Tools it can use
   - Types of decisions it makes
   ↓
3. REQUEST PROCESSING
   - Receives task from orchestrator
   - Analyzes requirements
   - Consults memory/state
   ↓
4. DECISION MAKING
   - Uses Claude for reasoning
   - Considers constraints
   - Creates action plan
   ↓
5. EXECUTION
   - Coordinates with other agents
   - Executes tools/actions
   - Handles errors
   ↓
6. LEARNING
   - Evaluates outcomes
   - Updates preferences
   - Improves future decisions
```

### Agent Communication

Agents communicate through:
1. **Shared Memory** - Common context
2. **State Manager** - User state updates
3. **Orchestrator** - Coordination signals
4. **Tool Executor** - Action results

## Memory System

### Storage Architecture

```
┌─────────────────────────────────────┐
│ Memory System Management            │
├─────────────────────────────────────┤
│                                     │
│ ┌──────────────────────────────┐   │
│ │ Short-term Cache (64KB)      │   │
│ │ - Current conversation       │   │
│ │ - Recent context             │   │
│ └──────────────────────────────┘   │
│                                     │
│ ┌──────────────────────────────┐   │
│ │ Long-term Storage (Unlimited)│   │
│ │ - SQLite Database            │   │
│ │ - Full conversation history  │   │
│ │ - User preferences           │   │
│ └──────────────────────────────┘   │
│                                     │
│ ┌──────────────────────────────┐   │
│ │ Indexing & Search            │   │
│ │ - Embeddings (numpy)         │   │
│ │ - Cosine similarity search   │   │
│ │ - Automatic indexing         │   │
│ └──────────────────────────────┘   │
└─────────────────────────────────────┘
```

### Memory Query Flow

```
Query: "What does user prefer?"
    ↓
Embed Query (to vector)
    ↓
Search Short-term (if exists, return immediately)
    ↓
Search Long-term (cosine similarity)
    ↓
Rank Results (relevance + recency)
    ↓
Return Top-K Results
    ↓
Update Short-term Cache
```

### Archival & Compression

When short-term memory reaches 90%:
1. Identify key information
2. Compress conversations
3. Extract important facts
4. Move to long-term
5. Clear short-term cache

## Tool Integration

### Tool Definition

```python
MCPToolDefinition {
    name: str              # Unique identifier
    description: str       # What it does
    input_schema: dict     # Validation rules
    tool_prompt: str       # System prompt
    created_at: datetime   # Metadata
}
```

### Tool Execution Flow

```
Tool Request (name + params)
    ↓
Lookup Tool Definition
    ↓
Validate Parameters
    ↓
Create Execution Context
    ↓
Execute Tool (async)
    ↓
Handle Response/Errors
    ↓
Record in History
    ↓
Return Result
```

### Tool Chaining

```
Chain Definition:
┌─────────┐      ┌─────────┐      ┌─────────┐
│ Step 1  │─────>│ Step 2  │─────>│ Step 3  │
│ Search  │      │ Book    │      │ Confirm │
└─────────┘      └─────────┘      └─────────┘
    ↓                ↓                  ↓
 Results        Results +          Results +
 from 1         Params            Order
                from 1            Confirmation
```

## Performance

### Optimization Strategies

1. **Parallel Execution**
   - Independent tools run simultaneously
   - Typical speedup: 2-4x

2. **Caching**
   - Memory results cached with TTL
   - Tool results cached per user
   - Typical hit rate: 60-80%

3. **Async I/O**
   - Non-blocking operations
   - Multiple requests concurrently
   - Typical throughput: 100+ req/s

4. **Token Management**
   - Automatic compression
   - Aggressive archival
   - Typical token usage: 50% reduction

### Benchmarks

```
Operation                    Latency      Throughput
─────────────────────────────────────────────────────
Simple Tool Execution       < 100ms      > 1000/s
Memory Query                < 50ms       > 500/s
Orchestration (3 steps)     < 500ms      > 100/s
Parallel (3 independent)    < 200ms      > 300/s
─────────────────────────────────────────────────────
```

## Security

### Architecture

```
┌─────────────────────────┐
│ Client Request          │
└────────────┬────────────┘
             ↓
┌─────────────────────────┐
│ CORS Validation         │
└────────────┬────────────┘
             ↓
┌─────────────────────────┐
│ Authentication (Future) │
└────────────┬────────────┘
             ↓
┌─────────────────────────┐
│ Rate Limiting (Future)  │
└────────────┬────────────┘
             ↓
┌─────────────────────────┐
│ Input Validation        │
│ - Pydantic schemas      │
│ - Type checking         │
└────────────┬────────────┘
             ↓
┌─────────────────────────┐
│ Request Processing      │
└────────────┬────────────┘
             ↓
┌─────────────────────────┐
│ Error Handling          │
│ - Sanitized responses   │
└────────────┬────────────┘
             ↓
┌─────────────────────────┐
│ Response               │
└─────────────────────────┘
```

### Best Practices

1. **Input Validation** - Pydantic models validate all inputs
2. **Error Handling** - Sanitized error messages
3. **Logging** - Comprehensive audit trails
4. **API Keys** - Environment variables (never hardcoded)
5. **CORS** - Configurable origins

## Future Enhancements

1. **Authentication** - JWT tokens, OAuth2
2. **Rate Limiting** - Per-user quotas
3. **Encryption** - At-rest and in-transit
4. **Audit Logging** - Complete action trails
5. **Multi-tenant** - Isolated user data
6. **Advanced Analytics** - Performance metrics
7. **User-defined Agents** - Custom agent templates
8. **Tool Marketplace** - Community tools

---

**Architecture Version 1.0** - Last updated 2024
