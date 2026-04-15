# Omnix Agent - Windows Setup Guide

## Quick Start (Windows)

### Prerequisites
- Python 3.11+ (from python.org)
- Docker Desktop (with WSL2)
- Git for Windows
- PostgreSQL (optional, can use Docker)
- Redis (optional, can use Docker)

### Option 1: Using Docker (Recommended)

#### Step 1: Install Prerequisites

1. **Docker Desktop**
   - Download from: https://www.docker.com/products/docker-desktop
   - Install and enable WSL2 backend

2. **Verify Installation**
```powershell
docker --version
docker-compose --version
```

#### Step 2: Setup Project

```powershell
# Navigate to Omnix folder
cd c:\Omnix

# Copy environment file
copy .env.example .env

# Edit .env with your API keys (use Notepad)
notepad .env
```

#### Step 3: Start Services

```powershell
# Build and start all services
docker-compose up -d

# Wait for services to start (30-60 seconds)

# Verify services are running
docker-compose ps

# Check API health
curl http://localhost:8000/health
```

#### Step 4: Access Application

- **API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **Health**: http://localhost:8000/health

#### Step 5: Stop Services

```powershell
docker-compose down

# With data cleanup
docker-compose down -v
```

---

### Option 2: Local Setup (Without Docker)

#### Step 1: Install PostgreSQL

1. Download from: https://www.postgresql.org/download/windows/
2. Install with default settings
3. Remember the password for `postgres` user

#### Step 2: Install Redis

For Windows, use Windows Subsystem for Linux (WSL2):

```powershell
# Enable WSL2
wsl --install

# In WSL terminal:
sudo apt-get update
sudo apt-get install redis-server
redis-server
```

Or use: https://github.com/microsoftarchive/redis/releases

#### Step 3: Setup Python Environment

```powershell
# Navigate to Omnix folder
cd c:\Omnix

# Create virtual environment
python -m venv venv

# Activate environment
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Copy environment file
copy .env.example .env

# Edit .env
notepad .env
```

#### Step 4: Setup Database

```powershell
# Create database in PostgreSQL
# Using pgAdmin or command line:

# In PowerShell (with PostgreSQL installed):
psql -U postgres -c "CREATE DATABASE omnix;"
psql -U postgres -c "CREATE USER omnix_user WITH PASSWORD 'omnix_password';"
psql -U postgres -c "ALTER ROLE omnix_user CREATEDB;"
```

Update `.env`:
```
DATABASE_URL=postgresql://omnix_user:omnix_password@localhost:5432/omnix
```

#### Step 5: Run Migrations

```powershell
# Inside venv
alembic upgrade head
```

#### Step 6: Start Services

In separate PowerShell windows:

```powershell
# Terminal 1: Start API
python main.py

# Terminal 2: Start Redis (in WSL)
wsl redis-server

# Terminal 3: Start Celery Worker
celery -A workers.tasks worker --loglevel=info

# Terminal 4: Start Celery Beat (optional)
celery -A workers.tasks beat --loglevel=info
```

Access at: http://localhost:8000

---

## Configuration Files

### `.env` File

Edit these with your keys:

```
# API Keys
OPENAI_API_KEY=sk-your-key-here
GOOGLE_MAPS_API_KEY=your-key
TWILIO_ACCOUNT_SID=AC...
TWILIO_AUTH_TOKEN=auth...
STRIPE_API_KEY=sk_test_...

# Database
DATABASE_URL=postgresql://user:password@localhost:5432/omnix

# Redis
REDIS_URL=redis://localhost:6379

# Server
HOST=0.0.0.0
PORT=8000

# Agent
AGENT_MODEL=gpt-4
AGENT_TEMPERATURE=0.7
```

---

## Testing the API

### Using PowerShell/Command Prompt

```powershell
# Check health
curl http://localhost:8000/health

# Get agent status
curl http://localhost:8000/api/v1/agent/status

# List tools
curl http://localhost:8000/api/v1/agent/tools
```

### Using Postman

1. Import collection from: `docs/postman_collection.json`
2. Set request to: `http://localhost:8000/api/v1/agent/chat`
3. Send POST request with body:

```json
{
  "message": "Find me a plumber and book an appointment",
  "conversation_id": null,
  "context": {}
}
```

### Using Python

```python
import requests

response = requests.post(
    "http://localhost:8000/api/v1/agent/chat",
    json={
        "message": "Find me a plumber",
        "conversation_id": None,
        "context": {}
    }
)

print(response.json())
```

---

## Common Issues on Windows

### Issue: Docker not starting
- Ensure WSL2 is installed: `wsl --install`
- Check Hyper-V is enabled: Settings → Programs → Turn Windows features on/off
- Restart Docker Desktop

### Issue: Port 5432 already in use
```powershell
# Find process using port
netstat -ano | findstr :5432

# Kill process
taskkill /PID <PID> /F
```

### Issue: PostgreSQL connection error
```powershell
# Verify PostgreSQL is running
net start postgresql-x64-<version>

# Test connection
psql -U postgres -h localhost
```

### Issue: Redis connection error
- Ensure Redis is running
- Check: `redis-cli ping`
- Should return: `PONG`

### Issue: Python package installation fails
```powershell
# Upgrade pip
python -m pip install --upgrade pip

# Try installation again with verbose
pip install -r requirements.txt -v
```

---

## IDE Setup

### VS Code Setup

1. **Install Extensions**
   - Python (Microsoft)
   - FastAPI (Magic)
   - PostgreSQL (Chris Kolkman)

2. **Select Python Interpreter**
   - Ctrl+Shift+P → Python: Select Interpreter
   - Choose: `./venv/Scripts/python.exe`

3. **Launch Configuration** (`.vscode/launch.json`)

```json
{
  "version": "0.2.0",
  "configurations": [
    {
      "name": "Omnix API",
      "type": "python",
      "request": "launch",
      "module": "uvicorn",
      "args": [
        "main:app",
        "--reload"
      ],
      "jinja": true,
      "cwd": "${workspaceFolder}"
    }
  ]
}
```

### PyCharm Setup

1. Create project from existing source
2. Set interpreter to venv
3. Configure run configuration:
   - Module name: `uvicorn`
   - Parameters: `main:app --reload`

---

## Deployment to Azure from Windows

### 1. Install Azure CLI

```powershell
# Using Chocolatey
choco install azure-cli

# Or download from: https://aka.ms/azure-cli
```

### 2. Login to Azure

```powershell
az login

# Opens browser for authentication
```

### 3. Deploy

```powershell
# Create resource group
az group create --name omnix-rg --location eastus

# Create container registry
az acr create --resource-group omnix-rg `
  --name omnixregistry --sku Basic

# Build and push image
az acr build --registry omnixregistry `
  --image omnix:latest .

# Create web app
az appservice plan create --name omnix-plan `
  --resource-group omnix-rg --sku B2 --is-linux

az webapp create --resource-group omnix-rg `
  --plan omnix-plan --name omnix-app `
  --deployment-container-image-name omnixregistry.azurecr.io/omnix:latest
```

---

## Database Backup on Windows

```powershell
# Backup PostgreSQL
$date = Get-Date -Format "yyyyMMdd"
pg_dump -U omnix_user -h localhost omnix > "C:\Backups\omnix_$date.sql"

# Restore
psql -U omnix_user -h localhost omnix < "C:\Backups\omnix_20240115.sql"
```

---

## Performance Tips

1. **Use Docker for best performance**
   - WSL2 provides Linux environment
   - Better resource management

2. **Allocate sufficient resources**
   - Docker: Settings → Resources
   - Memory: At least 4GB
   - CPU: At least 2 cores

3. **Disable Windows Defender scanning**
   - For development folders (temporarily)
   - Improves disk I/O

4. **Use SSD** for database and cache

---

## Next Steps

1. Review [README.md](./README.md)
2. Read [Architecture Guide](./docs/architecture.md)
3. Study [API Reference](./docs/api-reference.md)
4. Explore [Tool Development](./docs/tool-development.md)
5. Try example API calls in [docs](./docs/)

---

## Support

- Documentation: `/docs` folder
- Issues: GitHub Issues
- Email: support@omnix.dev
- Chat: GitHub Discussions
