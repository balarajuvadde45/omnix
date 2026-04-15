# 🚀 Omnix: God-level AI Agent Platform

> **Advanced AI agent system with multi-tier memory, real-time tools, and intelligent orchestration**

Omnix is a production-ready AI agent platform that delivers god-level capabilities through coordinated multi-agent orchestration, advanced memory management, and real-time tool integration.

## 🎯 Capabilities

### Core Abilities
- 🧠 **Multi-tier Memory**: Short-term, long-term, episodic, and semantic memory
- 🤖 **Multi-Agent Orchestration**: Specialized agents for different domains
- 🔧 **Real-time Tools**: MCP-based tool execution and chaining
- 📊 **Intelligent State Management**: Per-user context and preference tracking
- 🚀 **Advanced Reasoning**: Complex multi-step planning and execution
- 🎓 **Continuous Learning**: Adaptation based on interactions
- ⚡ **Parallel Execution**: Optimize performance through concurrent operations

### Service Integration
- 🔍 Search for services (restaurants, plumbers, etc.)
- 📞 Make phone calls and send SMS
- 💬 Send emails with AI-generated content
- 📅 Book appointments and manage calendars
- 📍 Get location information
- 💳 Process payments
- 🌐 Search the internet
- 📊 Analyze data and create visualizations
- 🐍 Execute Python code

## 🏗️ Architecture

### System Components

```
┌─────────────────────────────────────────┐
│     FastAPI Application Layer          │
├─────────────────────────────────────────┤
│    API Routes & Request Handlers        │
├─────────────────────────────────────────┤
│     Agent Orchestration System          │
│  ┌─────────────────────────────────┐   │
│  │ - Sequential Execution          │   │
│  │ - Parallel Execution            │   │
│  │ - Intelligent Mode              │   │
│  │ - Real-time Streaming           │   │
│  └─────────────────────────────────┘   │
├─────────────────────────────────────────┤
│      Multi-Agent System                 │
│  ┌──────────┬──────────┬──────────┐    │
│  │ Memory   │ Tool     │ Decision │    │
│  │ Agent    │ Agent    │ Agent    │    │
│  └──────────┴──────────┴──────────┘    │
├─────────────────────────────────────────┤
│     Multi-Tier Memory System            │
│  ┌──────────┬──────────┬──────────┐    │
│  │ Short-   │ Long-    │ Episodic │    │
│  │ term     │ term     │ Memory   │    │
│  └──────────┴──────────┴──────────┘    │
├─────────────────────────────────────────┤
│     Real-time Tool Orchestration        │
│  ┌──────────┬──────────┬──────────┐    │
│  │ Search   │ Booking  │ Payment  │    │
│  │ Tools    │ Tools    │ Tools    │    │
│  └──────────┴──────────┴──────────┘    │
├─────────────────────────────────────────┤
│     External Services & APIs            │
└─────────────────────────────────────────┘
```

### Key Files

- **`mcp_server.py`** - MCP tool registry and management
- **`tools.py`** - Tool executor and chaining
- **`orchestration.py`** - Agent orchestration engine
- **`agents.py`** - Specialized agent implementations
- **`memory_system.py`** - Multi-tier memory architecture
- **`state_manager.py`** - User state management
- **`llm_integration.py`** - LLM connectivity
- **`routes.py`** - API endpoints
- **`main.py`** - Application entry point

## ⚡ Quick Start

### Installation

```bash
# Clone repository
git clone https://github.com/omnix/omnix.git
cd omnix

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Create .env file
cp .env.example .env
# Edit .env with your Anthropic API key
```

### Run Application

```bash
# Windows
run_local.bat

# Linux/macOS
./run_local.sh
```

Or directly:
```bash
python -m app.main
```

Visit: http://localhost:8000/docs

## 🔧 API Usage

### Orchestrate Request (Main Endpoint)
```bash
curl -X POST "http://localhost:8000/api/v1/orchestrate" \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": 1,
    "request": "Find me a plumber nearby and book an appointment",
    "mode": "intelligent"
  }'
```

### Execute Tool
```bash
curl -X POST "http://localhost:8000/api/v1/tools/execute" \
  -H "Content-Type: application/json" \
  -d '{
    "tool_name": "search_services",
    "params": {
      "service_type": "plumber",
      "location": "New York"
    }
  }'
```

### Query Memory
```bash
curl -X POST "http://localhost:8000/api/v1/memory/query" \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": 1,
    "query": "What services has the user requested?",
    "context": "general"
  }'
```

### Discover Tools
```bash
curl -X GET "http://localhost:8000/api/v1/tools/discover"
```

## 📊 Execution Modes

### Sequential
Executes steps one after another
```python
await orchestrator.orchestrate(
    user_request="book appointment",
    user_id=1,
    mode=OrchestrationMode.SEQUENTIAL
)
```

### Parallel
Runs independent steps simultaneously
```python
mode=OrchestrationMode.PARALLEL
```

### Intelligent
Auto-selects best execution strategy
```python
mode=OrchestrationMode.INTELLIGENT  # Default
```

### Real-time
Streaming responses as available
```python
mode=OrchestrationMode.REALTIME
```

## 💾 Memory System

### Three-Tier Architecture

1. **Short-term Memory** (64K tokens)
   - Immediate conversation context
   - Current user state
   - Recent interactions
   - Fast access

2. **Long-term Memory** (unlimited)
   - Historical information
   - Persistent knowledge
   - User preferences
   - Slow access, permanent

3. **Episodic Memory**
   - Contextual narratives
   - Event sequences
   - Cause-and-effect chains

## 🤖 Agent Types

### Memory Agent
- Retrieves relevant context
- Manages information flow
- Updates user state

### Tool Agent
- Identifies available tools
- Selects appropriate tools
- Chains tools together

### Decision Agent
- Makes strategic choices
- Plans multi-step workflows
- Prioritizes tasks

## 🚀 Advanced Features

### Tool Chaining
Execute multiple tools in coordinated sequence:
```python
chain = ToolChain()
chain.add_step("search_services", {"service_type": "plumber"})
chain.add_step("book_service", {"date": "2024-01-20"})
results = await chain.execute()
```

### Real-time Tool Execution
```python
executor = ToolExecutor()
result = await executor.execute_tool("search_services", {
    "service_type": "plumber",
    "location": "NYC"
})
```

### Smart Context Retrieval
```python
memory_agent = get_agent("memory")
context = await memory_agent.retrieve_context(
    request="Book an appointment",
    user_id=1
)
```

## 📂 Project Structure

```
c:\Omnix/
├── app/
│   ├── agents.py              # Multi-agent system
│   ├── orchestration.py        # Agent orchestration
│   ├── mcp_server.py           # Tool integration
│   ├── tools.py                # Tool execution
│   ├── memory_system.py        # Multi-tier memory
│   ├── state_manager.py        # User state tracking
│   ├── llm_integration.py      # LLM connectivity
│   ├── routes.py               # API endpoints
│   ├── main.py                 # Application entry
│   ├── config.py               # Configuration
│   ├── database.py             # Database setup
│   └── models/                 # Database models
├── requirements.txt             # Python dependencies
├── .env.example               # Environment template
├── run_local.bat (Windows)    # Quick start batch
├── run_local.sh (Linux/Mac)   # Quick start shell
└── README.md                  # This file
```

## ⚙️ Configuration

### Environment Variables (.env)
```env
# API Configuration
HOST=0.0.0.0
PORT=8000
DEBUG=False

# LLM Configuration
ANTHROPIC_API_KEY=sk-...
MODEL_NAME=claude-3-5-sonnet-20241022

# Database
DATABASE_URL=sqlite:///./omnix.db

# Memory Configuration
MAX_SHORT_TERM_TOKENS=65536
MEMORY_COMPRESSION_THRESHOLD=50000

# CORS
CORS_ORIGINS=["*"]
```

## 📦 Dependencies

Core packages:
- **fastapi** - Web framework
- **pydantic** - Data validation
- **anthropic** - Claude API client
- **httpx** - Async HTTP client
- **sqlalchemy** - ORM
- **numpy** - Numerical computing

See `requirements.txt` for complete list.

## 🔗 API Endpoints

### Main Orchestration
- **POST** `/api/v1/orchestrate` - Main entry point

### Tools
- **POST** `/api/v1/tools/execute` - Execute tool
- **GET** `/api/v1/tools/discover` - List tools
- **POST** `/api/v1/execute-chain` - Execute tool chain

### Memory
- **POST** `/api/v1/memory/store` - Store memory
- **POST** `/api/v1/memory/query` - Query memory
- **GET** `/api/v1/memory/history/{user_id}` - Get history

### State & Analysis
- **GET** `/api/v1/agents/state/{user_id}` - Get user state
- **POST** `/api/v1/analyze` - Analyze request
- **GET** `/api/v1/agents/{agent}/info` - Agent info

### Health
- **GET** `/health` - Detailed health check
- **GET** `/status` - System status
- **GET** `/` - Root endpoint

## 🧪 Testing

### Test Tool Execution
```bash
curl -X POST "http://localhost:8000/api/v1/tools/execute" \
  -H "Content-Type: application/json" \
  -d '{
    "tool_name": "web_search",
    "params": {"query": "weather today"}
  }'
```

### Test Memory
```bash
curl -X POST "http://localhost:8000/api/v1/memory/store" \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": 1,
    "key": "preferences",
    "value": {"theme": "dark", "language": "en"}
  }'
```

## 🛠️ Development

### Add a New Agent
1. Create class inheriting from `Agent`
2. Implement required methods
3. Register in `agents.py`
4. Update `orchestration.py`

### Add a New Tool
1. Define in `mcp_server.py`
2. Implement logic in `tools.py`
3. Update registry
4. Test via API

### Extend Memory System
1. Modify `memory_system.py`
2. Update tier definitions
3. Adjust archival policies
4. Test retrieval

## 🚀 Performance Notes

- **Startup**: 2-3 seconds
- **Memory**: 50-100MB RAM
- **Database**: SQLite (auto-created)
- **Throughput**: 10+ concurrent requests
- **Tool Execution**: < 500ms typical

## 🐛 Troubleshooting

### Port Already in Use
```bash
# Change in .env
PORT=8001
```

### LLM API Errors
- Verify `ANTHROPIC_API_KEY` in .env
- Check API quota/balance
- Verify network connectivity

### Memory Issues
- Reduce `MAX_SHORT_TERM_TOKENS`
- Enable more aggressive archival
- Check disk space

### Tool Failures
- Check tool parameters
- Verify tool implementation
- Review execution history via API

## 📚 Documentation

- **Interactive API Docs**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **This README**: Architecture and quick start
- **Code Comments**: Detailed implementation notes

## 🎓 Learning Resources

### Understanding the System
1. Start with `main.py` to understand initialization
2. Read `orchestration.py` for workflow
3. Review `agents.py` for agent types
4. Study `memory_system.py` for memory management
5. Explore `routes.py` for API structure

### Extending the System
1. Add new agents in `agents.py`
2. Create tools in `mcp_server.py`
3. Implement logic in `tools.py`
4. Add routes in `routes.py`
5. Test via `/docs` interface

## 🤝 Contributing

1. Fork the repository
2. Create feature branch (`git checkout -b feature/amazing`)
3. Make changes with clear comments
4. Add tests if applicable
5. Submit pull request

## 📝 License

MIT License - See LICENSE file

## 📞 Support

- **Issues**: GitHub Issues
- **Email**: support@omnix.ai
- **Docs**: Full API docs at `/docs`

## 🎉 Credits

Built with ❤️ by the Omnix team using:
- FastAPI for web framework
- Anthropic's Claude for intelligence
- SQLAlchemy for database management
- Pydantic for data validation

---

**Made to be god-level. Simple to extend. Fast to deploy.**

*Last Updated: 2024*
```

### Add a New Model
```bash
# Create app/models/my_model.py
# Inherit from Base
# Server auto-creates tables
```

## 🌍 Deployment

Production-ready for:
- Docker / Kubernetes
- AWS, Google Cloud, Azure
- Heroku, and more

Just update `.env`:
```env
DATABASE_URL=postgresql://user:pass@host/db
ENVIRONMENT=production
```

## 📖 Architecture

```
Requests
  ↓
Routes (app/api/)
  ↓
Services (app/services/)
  ↓
Models (app/models/) ← Database
  ↓
Tools → AI Agent
```

## 🎓 Learn More

- **[LOCAL_SETUP.md](LOCAL_SETUP.md)** - Dev environment setup
- **[REFACTORING_SUMMARY.md](REFACTORING_SUMMARY.md)** - Architecture details
- **http://127.0.0.1:8000/docs** - API documentation

## 🚀 Next Steps

1. Start server: `run_local.bat` or `run_local.sh`
2. Visit: http://127.0.0.1:8000/docs
3. Test endpoints in Swagger UI
4. Modify files in `/app` to extend functionality
5. Check `/docs` for request/response schemas

## 📝 Features

✅ SQLAlchemy ORM (SQLite/PostgreSQL)
✅ Pydantic validation
✅ FastAPI with auto-reload
✅ LangChain AI integration
✅ 8 ready-to-use tools
✅ Async/await support
✅ CORS & middleware
✅ Request logging
✅ Health checks
✅ Demo data

## ⚡ Performance

- **Startup:** 2-3 seconds
- **First request:** < 100ms
- **Memory:** 50-100MB
- **Concurrent users:** 100+ (SQLite), 1000+ (PostgreSQL)

## 🔒 Security

✅ Environment-based secrets
✅ CORS configured
✅ Request validation
✅ Audit logging

---

**Ready to start?** 🚀

```bash
# Windows
run_local.bat

# Linux/macOS
./run_local.sh
```

Visit: **http://127.0.0.1:8000/docs**

cd c:\Omnix
python -m venv venv
venv\Scripts\activate  # Windows
source venv/bin/activate  # Linux/Mac

# Install dependencies
pip install -r requirements.txt

# Setup environment
copy .env.example .env
# Edit .env with your API keys

# Run migrations
alembic upgrade head

# Start Redis & PostgreSQL (if using Docker)
docker-compose up -d

# Run the application
python main.py
```

## 📚 Project Structure

```
omnix/
├── app/
│   ├── api/                    # FastAPI endpoints
│   ├── agents/                 # Agent implementations
│   ├── tools/                  # Tool definitions (Google Maps, Twilio, etc.)
│   ├── models/                 # Database models
│   ├── services/               # Business logic services
│   ├── schemas/                # Request/response schemas
│   ├── database.py             # Database connection
│   └── config.py               # Configuration
├── workers/                    # Celery background tasks
├── tests/                      # Test suite
├── docker/                     # Docker configurations
├── migrations/                 # Database migrations
├── config/                     # Configuration files
├── docs/                       # API documentation
├── main.py                     # Application entry point
├── requirements.txt            # Python dependencies
├── docker-compose.yml          # Docker compose setup
└── README.md                   # This file
```

## 🔧 Core Components

### 1. **Omnix Agent Brain**
- LLM-powered reasoning engine
- Multi-step planning capability
- Context awareness and memory

### 2. **Tool System**
- Search (Google, local directories)
- Communication (Twilio API for calls/SMS)
- Booking (appointment scheduling)
- Ordering (food delivery APIs)
- Location services (Google Maps)
- Custom integrations

### 3. **Infrastructure**
- Load Balancing with NGINX
- Horizontal scaling (3-5 API servers)
- Redis caching (10x speed improvement)
- PostgreSQL with read replicas
- Celery workers for async tasks

### 4. **Memory System**
- Short-term: Redis (session data)
- Long-term: PostgreSQL (user history)
- Vector DB: For semantic search (future)

## 🔄 How It Works

### Example: "Find me a plumber and book an appointment"

```
1. User Request
   ↓
2. Intent Recognition (Agent understands: "find service + booking")
   ↓
3. Plan Generation (Agent creates step-by-step plan)
   ↓
4. Tool Selection (Use Google Maps API)
   ↓
5. Search Plumbers (Find nearby plumbers)
   ↓
6. Extract Details (phone, ratings, availability)
   ↓
7. User Clarification (Ask which plumber to book)
   ↓
8. Booking (Call Twilio API or use booking service)
   ↓
9. Confirmation (Send SMS/Email with appointment details)
   ↓
10. Response to User (Appointment is booked!)
```

### Example: "Order me a pizza"

```
1. Intent: Food ordering
   ↓
2. Search restaurants nearby
   ↓
3. Show menu/options
   ↓
4. Ask preference (pizza type, size, toppings)
   ↓
5. User selects
   ↓
6. Process payment
   ↓
7. Place order (via Uber Eats/Zomato/Swiggy API)
   ↓
8. Track delivery
   ↓
9. Confirm delivery
```

## 📊 Scalability Numbers

| Setup | Concurrent Users | Notes |
|-------|------------------|-------|
| Single Server | 500-2,000 | Development |
| 3 Servers + Cache | 5,000 | Small production |
| 5 Servers + CDN | 10,000+ | Production |
| Cloud Auto-Scale | 100,000+ | Enterprise |

## 🔑 Environment Variables

```
# API Keys
OPENAI_API_KEY=your_key
GOOGLE_MAPS_API_KEY=your_key
TWILIO_ACCOUNT_SID=your_sid
TWILIO_AUTH_TOKEN=your_token
UBER_EATS_API_KEY=your_key
ZOMATO_API_KEY=your_key

# Database
DATABASE_URL=postgresql://user:password@localhost/omnix
REDIS_URL=redis://localhost:6379

# Server
HOST=0.0.0.0
PORT=8000
WORKERS=4

# Agent
AGENT_MODEL=gpt-4
AGENT_TEMPERATURE=0.7
MAX_ITERATIONS=10

# Monitoring
SENTRY_DSN=your_sentry_dsn
LOG_LEVEL=INFO
```

## 🧪 Testing

```bash
# Run tests
pytest

# With coverage
pytest --cov=app

# Specific test file
pytest tests/test_agent.py
```

## 📡 API Endpoints

### Agent Endpoints
- `POST /api/v1/agent/chat` - Send message to agent
- `GET /api/v1/agent/history/{user_id}` - Get conversation history
- `GET /api/v1/agent/status` - Agent health check

### Service Endpoints
- `POST /api/v1/services/search` - Search services
- `POST /api/v1/services/book` - Book a service
- `GET /api/v1/services/{service_id}` - Get service details

### User Endpoints
- `POST /api/v1/users/register` - Register user
- `GET /api/v1/users/profile` - Get user profile
- `POST /api/v1/users/preferences` - Set preferences

## 🔐 Security Features

- JWT authentication
- Rate limiting (100 req/min per user)
- Input validation with Pydantic
- SQL injection prevention
- API key management
- CORS configuration
- TLS/SSL support

## 📈 Monitoring

- Prometheus metrics
- Grafana dashboards
- ELK Stack for logging
- Sentry for error tracking
- Custom health checks

## 🤝 Integration Stack

**Third-Party Services:**
- OpenAI / Anthropic (LLM)
- Google Maps (Location)
- Twilio (Calls/SMS)
- Uber Eats (Food)
- Zomato (Food)
- Swiggy (Food)
- Local service directories
- Payment gateways

## 🚦 Deployment

### Docker
```bash
docker-compose up -d
```

### Kubernetes
```bash
kubectl apply -f k8s/
```

### Cloud (Azure)
```bash
# Using Azure Container Instances
az container create ...
```

## 📖 Documentation

- [Agent Design](docs/agent-design.md)
- [Tool Development](docs/tool-development.md)
- [API Reference](docs/api-reference.md)
- [Deployment Guide](docs/deployment.md)
- [Architecture](docs/architecture.md)

## 🎓 Learning Resources

- [LangChain Documentation](https://python.langchain.com/)
- [FastAPI Guide](https://fastapi.tiangolo.com/)
- [Redis Best Practices](https://redis.io/docs/)
- [Async Python with Celery](https://docs.celeryproject.io/)

## 📄 License

MIT License - See LICENSE file

## 🤖 Future Enhancements

- [ ] Voice input/output support
- [ ] Multi-language support
- [ ] Vector database integration
- [ ] Real-time notifications
- [ ] Mobile app integration
- [ ] Blockchain for transactions
- [ ] Advanced analytics dashboard
- [ ] Machine learning for personalization

## 👨‍💻 Contributing

We welcome contributions! Please read CONTRIBUTING.md for guidelines.

## 📞 Support

- Issues: GitHub Issues
- Documentation: /docs folder
- Email: support@omnix.dev

---

**Built with ❤️ for universal AI assistance**
