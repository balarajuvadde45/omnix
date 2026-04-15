# 🔧 Omnix Deployment & Operations Guide

## Pre-Flight Checklist

### System Requirements
- Python 3.11+
- 2GB RAM minimum (4GB recommended)
- 10GB disk space
- Internet connection (for Anthropic API)

### Dependencies
```bash
pip install --upgrade pip setuptools wheel

# Core
pip install fastapi==0.104.1
pip install uvicorn==0.24.0
pip install anthropic==0.25.0

# Data
pip install pydantic==2.5.0
pip install pydantic-settings==2.1.0

# Utils
pip install numpy==1.24.3
pip install scikit-learn==1.3.2
pip install python-multipart==0.0.6

# Optional
pip install redis==5.0.0  # For distributed caching
pip install sqlalchemy==2.0.23  # For persistent storage
pip install psycopg2-binary==2.9.9  # For PostgreSQL
```

---

## Installation

### Step 1: Clone/Setup
```bash
cd c:\Omnix
# Or create fresh:
mkdir Omnix && cd Omnix
```

### Step 2: Create virtual environment
```bash
python -m venv venv
.\venv\Scripts\activate  # Windows
# or: source venv/bin/activate  # Mac/Linux
```

### Step 3: Install dependencies
```bash
pip install -r requirements.txt
```

### Step 4: Configure environment
Create `.env` file:
```env
# API
HOST=0.0.0.0
PORT=8000
DEBUG=False
ENVIRONMENT=development

# LLM
ANTHROPIC_API_KEY=sk-ant-xxxxxxxxxxxxxx
MODEL_NAME=claude-3-5-sonnet-20241022
MAX_TOKENS=8096

# Memory
MAX_SHORT_TERM_TOKENS=65536
MAX_LONG_TERM_TOKENS=1048576
MEMORY_COMPRESSION_THRESHOLD=0.9
COMPRESSION_CHECK_INTERVAL=100

# Logging
LOG_LEVEL=INFO  # DEBUG, INFO, WARNING, ERROR, CRITICAL
LOG_FORMAT=json

# Database (optional)
DATABASE_URL=sqlite:///./omnix.db
# Or PostgreSQL:
# DATABASE_URL=postgresql://user:pass@localhost/omnix

# Cache (optional)
REDIS_URL=redis://localhost:6379/0
```

### Step 5: Run server
```bash
python app/main.py
```

**Output:**
```
INFO:     Uvicorn running on http://0.0.0.0:8000
INFO:     Press CTRL+C to quit
```

---

## Verification

### 1. Health Check
```bash
curl http://localhost:8000/api/v1/health
# Response: {"status": "healthy", "timestamp": "..."}
```

### 2. System Info
```bash
curl http://localhost:8000/api/v1/system/info
# Response: {agents_count: 0, memory_usage_mb: 12, ...}
```

### 3. Skills Discovery
```bash
curl http://localhost:8000/api/v1/skills/discover
# Response: {skills: [...], count: 0}
```

### 4. Simple Orchestration Test
```bash
curl -X POST http://localhost:8000/api/v1/orchestrate \
  -H "Content-Type: application/json" \
  -d '{"user_id": 1, "request": "Say hello"}'
```

---

## Production Configuration

### 1. Web Server (Gunicorn)

Create `gunicorn_config.py`:
```python
import multiprocessing

bind = "0.0.0.0:8000"
workers = multiprocessing.cpu_count() * 2 + 1
worker_class = "uvicorn.workers.UvicornWorker"
worker_connections = 1000
timeout = 300
keepalive = 5
max_requests = 10000
max_requests_jitter = 1000
```

Run:
```bash
gunicorn -c gunicorn_config.py app.main:app
```

### 2. Nginx Reverse Proxy

`/etc/nginx/sites-available/omnix`:
```nginx
upstream omnix {
    least_conn;
    server 127.0.0.1:8000;
    server 127.0.0.1:8001;
    server 127.0.0.1:8002;
}

server {
    listen 80;
    server_name api.omnix.io;

    client_max_body_size 10M;

    location /api/v1/stream {
        proxy_pass http://omnix;
        proxy_http_version 1.1;
        proxy_set_header Connection "";
        proxy_buffering off;
    }

    location / {
        proxy_pass http://omnix;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_set_header Host $host;
        proxy_read_timeout 300s;
    }
}
```

Enable:
```bash
sudo ln -s /etc/nginx/sites-available/omnix /etc/nginx/sites-enabled/
nginx -t
sudo systemctl reload nginx
```

### 3. Systemd Service

`/etc/systemd/system/omnix.service`:
```ini
[Unit]
Description=Omnix God-Level Agent Platform
After=network.target

[Service]
Type=notify
User=omnix
WorkingDirectory=/var/www/omnix
Environment="PATH=/var/www/omnix/venv/bin"
ExecStart=/var/www/omnix/venv/bin/gunicorn -c /var/www/omnix/gunicorn_config.py app.main:app
Restart=always
RestartSec=10
StandardOutput=journal
StandardError=journal

[Install]
WantedBy=multi-user.target
```

Start:
```bash
sudo systemctl daemon-reload
sudo systemctl enable omnix
sudo systemctl start omnix
sudo systemctl status omnix
```

### 4. PostgreSQL Database

```bash
# Create database
createdb omnix_production

# Run migrations (when ready)
alembic upgrade head
```

Update `.env`:
```env
DATABASE_URL=postgresql://omnix_user:secure_password@localhost:5432/omnix_production
```

### 5. Redis Cache

```bash
# Install Redis
# macOS:
brew install redis

# Ubuntu:
sudo apt-get install redis-server

# Start:
redis-server

# Test:
redis-cli ping  # PONG
```

Update `.env`:
```env
REDIS_URL=redis://localhost:6379/0
CACHE_TTL=3600
```

---

## Monitoring & Logging

### Structured Logging

Update `.env`:
```env
LOG_LEVEL=INFO
LOG_FORMAT=json
```

Logs are JSON-formatted for easy parsing:
```json
{"timestamp": "2025-04-15T10:30:00Z", "level": "INFO", "message": "...", "request_id": "..."}
```

### Prometheus Metrics

Create `metrics.py`:
```python
from prometheus_client import Counter, Histogram, start_http_server

orchestration_counter = Counter('omnix_orchestrations', 'Total orchestrations', ['status'])
latency_histogram = Histogram('omnix_latency_seconds', 'Orchestration latency', buckets=(0.1, 0.5, 1, 2, 5, 10))
memory_usage = Gauge('omnix_memory_bytes', 'Memory usage')

# Start metrics server on :9090
start_http_server(9090)
```

### Health Checks

```bash
# Liveness probe
curl http://localhost:8000/api/v1/health

# Readiness probe (with deeper checks)
curl http://localhost:8000/api/v1/ready
```

---

## Scaling Deployment

### Multi-Instance Setup

```
                    Load Balancer (Nginx)
                           |
        ┌──────────────────┼──────────────────┐
        |                  |                  |
     Instance 1         Instance 2         Instance 3
     (port 8001)        (port 8002)        (port 8003)
        |                  |                  |
        └──────────────────┼──────────────────┘
                           |
              Shared Redis (distributed cache)
              Shared PostgreSQL (data)
                           |
              Anthropic API (LLM)
```

### Start Multiple Instances
```bash
# Terminal 1
PORT=8001 python app/main.py

# Terminal 2
PORT=8002 python app/main.py

# Terminal 3
PORT=8003 python app/main.py
```

Configure Nginx to load-balance between them (see above).

### Database Sharing
All instances connect to same PostgreSQL → Shared memory & state

### Cache Sharing
All instances connect to same Redis → Unified cache

---

## Troubleshooting

### Issue: "ANTHROPIC_API_KEY not found"
```bash
# Check .env file exists
ls -la .env

# Check key is set
echo $ANTHROPIC_API_KEY

# They need to match
cat .env | grep ANTHROPIC_API_KEY
```

**Fix:**
```env
# .env
ANTHROPIC_API_KEY=sk-ant-xxxxxxxxxxxxxxxxxxxxx
```

### Issue: "Address already in use"
```bash
# Port 8000 is taken
lsof -i :8000  # Find process
kill -9 <PID>

# Or use different port
PORT=8001 python app/main.py
```

### Issue: "Memory grows indefinitely"
```bash
# Check memory stats
curl http://localhost:8000/api/v1/memory/stats/1

# Reduce token limits
MAX_SHORT_TERM_TOKENS=32768  # Lower from 65536

# Or increase compression
MEMORY_COMPRESSION_THRESHOLD=0.8  # Lower from 0.9
```

### Issue: "Tools not calling"
```bash
# Enable debug logging
LOG_LEVEL=DEBUG

# Check agent logs for JSON parsing
# Look for: "Extracted tool call:" or "Failed to parse JSON"

# Verify tool schema
curl http://localhost:8000/api/v1/tools/discover
```

### Issue: "High latency"
```bash
# Check which tools are slow
LOG_LEVEL=DEBUG

# Profile them
curl -X POST http://localhost:8000/api/v1/tools/execute \
  -H "Content-Type: application/json" \
  -d '{"tool_name": "search", "args": {...}}'

# May need optimization or parallel execution
```

### Issue: "Connection timeout"
```bash
# Check API is running
curl http://localhost:8000/api/v1/health

# Check firewall
sudo ufw allow 8000/tcp  # Ubuntu

# Check CORS if from browser
# Should be allowed in main.py
```

---

## Backup & Recovery

### Automated Backups

Create `backup.py`:
```python
import subprocess
from datetime import datetime

def backup_database():
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    dump_file = f"backups/omnix_{timestamp}.sql"
    
    cmd = f"pg_dump omnix_production > {dump_file}"
    subprocess.run(cmd, shell=True)
    print(f"✓ Backed up to {dump_file}")

def backup_memory():
    # Export in-memory data
    omnix = GodLevelOmnixSystem()
    state = omnix.export_state()
    
    with open(f"backups/memory_{timestamp}.json", "w") as f:
        json.dump(state, f)
    print(f"✓ Backed up memory")

if __name__ == "__main__":
    backup_database()
    backup_memory()
```

Schedule with cron:
```bash
# Daily at 2 AM
0 2 * * * /opt/omnix/backup.sh
```

### Recovery

```bash
# Restore database
psql omnix_production < backups/omnix_20250415_020000.sql

# Restore memory (if needed)
# Restart application, it loads from DB
systemctl restart omnix
```

---

## Performance Tuning

### Connection Pooling
```python
# In models.py or database.py
from sqlalchemy.pool import QueuePool

engine = create_engine(
    DATABASE_URL,
    poolclass=QueuePool,
    pool_size=20,
    max_overflow=40,
    pool_recycle=3600,
)
```

### Memory Tier Sizing

Based on usage patterns:

```env
# Light usage (< 100 requests/day)
MAX_SHORT_TERM_TOKENS=32768
MAX_LONG_TERM_TOKENS=262144

# Medium usage (100-1000 requests/day)
MAX_SHORT_TERM_TOKENS=65536
MAX_LONG_TERM_TOKENS=1048576

# Heavy usage (> 1000 requests/day)
MAX_SHORT_TERM_TOKENS=131072
MAX_LONG_TERM_TOKENS=4194304

# Very heavy (production enterprise)
MAX_SHORT_TERM_TOKENS=262144
MAX_LONG_TERM_TOKENS=16777216
```

### Compression Tuning

```env
# More aggressive compression
MEMORY_COMPRESSION_THRESHOLD=0.7
COMPRESSION_CHECK_INTERVAL=50

# Less aggressive (for quality)
MEMORY_COMPRESSION_THRESHOLD=0.95
COMPRESSION_CHECK_INTERVAL=200
```

---

## Security Hardening

### 1. API Authentication

```python
# In routes_omnix.py
from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthCredentials

security = HTTPBearer()

async def verify_token(credentials: HTTPAuthCredentials = Depends(security)):
    token = credentials.credentials
    if not verify_api_key(token):
        raise HTTPException(status_code=401)
    return token

@app.post("/api/v1/orchestrate")
async def orchestrate(
    req: OrchestrateRequest,
    token: str = Depends(verify_token)
):
    # ... rest of handler
```

### 2. Rate Limiting

```python
from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter

@app.post("/api/v1/orchestrate")
@limiter.limit("100/minute")
async def orchestrate(req, request: Request):
    # ...
```

### 3. Input Validation

```python
from pydantic import BaseModel, Field, validator

class OrchestrateRequest(BaseModel):
    user_id: int = Field(..., gt=0, le=999999999)
    request: str = Field(..., min_length=1, max_length=10000)
    
    @validator('request')
    def sanitize_request(cls, v):
        # Remove dangerous characters
        return v.replace("<", "&lt;").replace(">", "&gt;")
```

### 4. Secrets Management

Use environment variables only, never in code:

```bash
# Never do:
api_key = "sk-ant-xxx"  # ❌

# Always do:
api_key = os.getenv("ANTHROPIC_API_KEY")  # ✅
```

### 5. HTTPS/TLS

```nginx
server {
    listen 443 ssl http2;
    ssl_certificate /etc/ssl/omnix.crt;
    ssl_certificate_key /etc/ssl/omnix.key;
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers HIGH:!aNULL:!MD5;
    # ...
}
```

---

## Disaster Recovery Plan

### RTO (Recovery Time Objective): 1 hour
### RPO (Recovery Point Objective): 15 minutes

### Checklist
- [ ] Daily database backups to S3
- [ ] Hot standby instance ready
- [ ] DNS failover configured
- [ ] Incident response team trained
- [ ] Communication plan ready
- [ ] Regular DR drills (quarterly)

---

## Monitoring Checklist

Daily:
- [ ] API response times < 2s
- [ ] Error rate < 1%
- [ ] Memory growth normal
- [ ] All instances healthy

Weekly:
- [ ] Backup verification
- [ ] Security scan
- [ ] Performance audit
- [ ] Log review

Monthly:
- [ ] Capacity planning review
- [ ] DR test
- [ ] Security audit
- [ ] Cost analysis

---

## Contact & Support

- **Issues?** Check logs first: `tail -f /var/log/omnix.log`
- **Slow?** Profile CPU/memory: `top`, `htop`
- **Errors?** Enable DEBUG logging
- **Need help?** Check GOD_LEVEL.md & QUICK_REFERENCE.md

---

**Deploy with confidence.** 🚀

*Last Updated: April 2025*
