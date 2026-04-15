# Deployment Guide for Omnix Agent

## Prerequisites

- Docker & Docker Compose
- Python 3.9+
- PostgreSQL 12+
- Redis 6+
- Domain name (for production)
- SSL certificate (for production)
- API keys for integrations

## Local Development

### 1. Setup Environment

```bash
# Clone repository
git clone <repo-url>
cd omnix

# Create Python environment
python -m venv venv

# Activate environment
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Copy environment file
copy .env.example .env
# Edit .env with your settings
```

### 2. Setup Database

```bash
# Initialize migrations
alembic init migrations

# Create migration
alembic revision --autogenerate -m "Initial schema"

# Apply migrations (locally)
alembic upgrade head
```

### 3. Run Locally

```bash
# Terminal 1: Start API
python main.py

# Terminal 2: Start Redis
redis-server

# Terminal 3: Start Celery Worker
celery -A workers.tasks worker --loglevel=info

# Terminal 4: Start Celery Beat (for scheduled tasks)
celery -A workers.tasks beat --loglevel=info
```

Access at: `http://localhost:8000`

---

## Docker Deployment

### 1. Using Docker Compose (Recommended)

```bash
# Build images
docker-compose build

# Start all services
docker-compose up -d

# View logs
docker-compose logs -f api

# Stop services
docker-compose down
```

Services will be available at:
- API: `http://localhost:8000`
- PostgreSQL: `localhost:5432`
- Redis: `localhost:6379`
- NGINX: `http://localhost:80`

### 2. Scale API Servers

```bash
# Scale to 5 API instances
docker-compose up -d --scale api=5

# NGINX will automatically load balance
```

### 3. Verify Health

```bash
# Check API health
curl http://localhost:8000/health

# Check all services
docker-compose ps
```

---

## Production Deployment

### Option 1: AWS EC2 with Docker

#### 1. Launch EC2 Instance

```bash
# Use Ubuntu 20.04 LTS AMI
# Type: t3.large (minimum for 10k users)
# Storage: 100GB GP3
# Security Groups: Allow 80, 443
```

#### 2. Install Docker

```bash
#!/bin/bash
sudo apt-get update
sudo apt-get install -y docker.io docker-compose
sudo usermod -aG docker $USER
sudo systemctl enable docker
```

#### 3. Deploy Application

```bash
# Clone repository
git clone <repo-url>
cd omnix

# Configure environment
cp .env.example .env
# Edit .env with production values

# Start services
docker-compose -f docker-compose.yml -f docker-compose.prod.yml up -d

# Verify
docker-compose ps
```

#### 4. Setup SSL with Let's Encrypt

```bash
# Install Certbot
sudo apt-get install -y certbot python3-certbot-nginx

# Get certificate
sudo certbot certonly --standalone -d yourdomain.com

# Update NGINX config to use certificate
# Restart NGINX
docker-compose restart nginx
```

### Option 2: Azure Container Instances

#### 1. Create Container Registry

```bash
# Create registry
az acr create --resource-group myResourceGroup \
  --name omnixregistry --sku Basic

# Build and push images
az acr build --registry omnixregistry \
  --image omnix:latest .
```

#### 2. Deploy Container Group

```bash
az container create \
  --resource-group myResourceGroup \
  --name omnix-agent \
  --image omnixregistry.azurecr.io/omnix:latest \
  --ports 80 443 \
  --environment-variables \
    DATABASE_URL="postgresql://..." \
    REDIS_URL="redis://..." \
  --cpu 2 \
  --memory 4
```

### Option 3: Kubernetes

#### 1. Create Kubernetes Deployment

```yaml
# k8s/deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: omnix-api
spec:
  replicas: 5
  selector:
    matchLabels:
      app: omnix
  template:
    metadata:
      labels:
        app: omnix
    spec:
      containers:
      - name: api
        image: omnix:latest
        ports:
        - containerPort: 8000
        env:
        - name: DATABASE_URL
          valueFrom:
            secretKeyRef:
              name: omnix-secrets
              key: database-url
        resources:
          requests:
            memory: "256Mi"
            cpu: "250m"
          limits:
            memory: "512Mi"
            cpu: "500m"
```

#### 2. Deploy to Kubernetes

```bash
# Create namespace
kubectl create namespace omnix

# Create secrets
kubectl create secret generic omnix-secrets \
  --from-literal=database-url="postgresql://..." \
  -n omnix

# Deploy
kubectl apply -f k8s/deployment.yaml -n omnix

# Check deployment
kubectl get pods -n omnix
kubectl logs -f deployment/omnix-api -n omnix
```

---

## Database Setup

### PostgreSQL Configuration

```bash
# Connect to database
psql -U postgres -h localhost

# Create database
CREATE DATABASE omnix;

# Create user
CREATE USER omnix_user WITH PASSWORD 'secure_password';

# Grant privileges
ALTER ROLE omnix_user SET client_encoding TO 'utf8';
ALTER ROLE omnix_user SET default_transaction_isolation TO 'read committed';
ALTER ROLE omnix_user SET default_transaction_deferrable TO on;
ALTER ROLE omnix_user SET default_timezone TO 'UTC';
GRANT ALL PRIVILEGES ON DATABASE omnix TO omnix_user;
```

### Run Migrations

```bash
# Apply all migrations
alembic upgrade head

# View migration status
alembic current
alembic history

# Rollback if needed
alembic downgrade -1
```

### Backup Database

```bash
# Backup
pg_dump omnix > backup_$(date +%Y%m%d).sql

# Restore
psql omnix < backup_20240115.sql
```

---

## Redis Configuration

### Redis Persistence

Edit `docker/redis.conf`:

```
# RDB Snapshots
save 900 1      # Save if 1 key changed in 900 seconds
save 300 10     # Save if 10 keys changed in 300 seconds
save 60 10000   # Save if 10000 keys changed in 60 seconds

# AOF Persistence
appendonly yes
appendfsync everysec
```

### Redis Security

```bash
# Set password
requirepass your_secure_password

# In .env
REDIS_URL=redis://:password@localhost:6379
```

---

## Monitoring & Logging

### 1. Prometheus Metrics

```yaml
# config/prometheus.yml
global:
  scrape_interval: 15s

scrape_configs:
  - job_name: 'omnix'
    static_configs:
      - targets: ['localhost:8000']
```

### 2. Grafana Dashboards

```bash
# Access Grafana
http://localhost:3000

# Default credentials: admin/admin

# Add Prometheus as data source
# Import dashboard: 1860 (Node Exporter)
```

### 3. ELK Stack (Optional)

```bash
# Start ELK
docker-compose -f docker-compose.elk.yml up -d

# Kibana dashboard
http://localhost:5601
```

### 4. Sentry Error Tracking

```bash
# Setup Sentry project
# Get SENTRY_DSN

# Update .env
SENTRY_DSN=https://xxx@sentry.io/xxx

# Errors will be tracked automatically
```

---

## Performance Tuning

### 1. PostgreSQL Tuning

```sql
-- For 10k users
ALTER SYSTEM SET shared_buffers = '256MB';
ALTER SYSTEM SET effective_cache_size = '1GB';
ALTER SYSTEM SET maintenance_work_mem = '64MB';
ALTER SYSTEM SET random_page_cost = 1.1;
ALTER SYSTEM SET effective_io_concurrency = 200;
ALTER SYSTEM SET work_mem = '16MB';
ALTER SYSTEM SET min_wal_size = '1GB';
ALTER SYSTEM SET max_wal_size = '4GB';
```

### 2. Redis Optimization

```
# Increase max memory
maxmemory 2gb
maxmemory-policy allkeys-lru
```

### 3. NGINX Tuning

```nginx
worker_processes auto;
worker_connections 10000;
keepalive_timeout 65;
client_max_body_size 100M;
```

---

## SSL/TLS Configuration

### 1. Generate Self-Signed Cert (Dev)

```bash
openssl req -x509 -newkey rsa:4096 \
  -keyout key.pem -out cert.pem \
  -days 365 -nodes
```

### 2. Use Let's Encrypt (Prod)

```bash
# Install Certbot
sudo apt-get install certbot python3-certbot-nginx

# Get certificate
sudo certbot certonly --standalone \
  -d yourdomain.com \
  -d www.yourdomain.com

# Certificate location:
# /etc/letsencrypt/live/yourdomain.com/
```

### 3. Auto-Renewal

```bash
# Add cron job
sudo crontab -e

# Add:
0 2 * * * certbot renew --quiet
```

---

## Scaling Strategy

### For 1,000 Users
- Single t3.medium EC2
- PostgreSQL on AWS RDS
- Redis ElastiCache
- 1 API instance

### For 10,000 Users
- 3x t3.large EC2 (auto-scaling group)
- PostgreSQL RDS (multi-AZ)
- Redis Cluster
- 5-7 API instances
- Load balancer

### For 100,000+ Users
- 10-20 t3.xlarge EC2
- PostgreSQL with read replicas
- Redis Cluster (high availability)
- 20-30 API instances
- CDN (CloudFront)
- Multi-region deployment

---

## Backup & Disaster Recovery

### 1. Automated Backups

```bash
#!/bin/bash
# backup.sh
DATE=$(date +%Y%m%d)

# Database backup
pg_dump $DATABASE_URL > /backups/db_$DATE.sql
gzip /backups/db_$DATE.sql

# Upload to S3
aws s3 cp /backups/db_$DATE.sql.gz \
  s3://omnix-backups/database/

# Redis backup
redis-cli --rdb /backups/redis_$DATE.rdb
aws s3 cp /backups/redis_$DATE.rdb \
  s3://omnix-backups/redis/
```

### 2. Cron Schedule

```bash
# Hourly backups
0 * * * * /path/to/backup.sh
```

### 3. Disaster Recovery

```bash
# Restore from backup
psql $NEW_DATABASE < /backups/db_20240115.sql

# Verify
psql $NEW_DATABASE -c "SELECT COUNT(*) FROM users;"
```

---

## Troubleshooting

### High Memory Usage
```bash
# Check memory
free -h

# Restart Docker services
docker-compose restart

# Scale down if needed
docker-compose up -d --scale worker=2
```

### Database Connection Errors
```bash
# Test connection
psql -h localhost -U omnix_user -d omnix

# Check connection pool
SELECT count(*) FROM pg_stat_activity;

# Increase pool size in config.py
pool_size=30
max_overflow=60
```

### API Timeouts
```bash
# Increase timeouts
proxy_connect_timeout 120s;
proxy_send_timeout 120s;
proxy_read_timeout 120s;

# Restart NGINX
docker-compose restart nginx
```

---

## Health Checks

```bash
# API Health
curl -v http://localhost:8000/health

# Database
docker-compose exec postgres pg_isready

# Redis
docker-compose exec redis redis-cli ping

# Celery tasks
docker-compose exec worker celery -A workers.tasks inspect active
```

---

## Cleanup

```bash
# Remove all containers
docker-compose down

# Remove with volumes (WARNING: DELETES DATA)
docker-compose down -v

# Remove images
docker rmi omnix:latest
```

---

## Support

- Documentation: `/docs`
- Issues: GitHub Issues
- Email: deploy@omnix.dev
# Deployment Guide

## Quick Start with Docker

### 1. Prerequisites
- Docker Desktop installed
- Docker Compose installed
- Git

### 2. Clone & Setup

```bash
cd c:\Omnix
cp .env.example .env
# Edit .env with your API keys
```

### 3. Run with Docker Compose

```bash
# Start all services
docker-compose up -d

# Check status
docker-compose ps

# View logs
docker-compose logs -f api

# Stop services
docker-compose down
```

### 4. Access the Application

- **API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health

---

## Production Deployment

### Azure Container Instances

#### Step 1: Create Resource Group
```bash
az group create --name omnix-rg --location eastus
```

#### Step 2: Create Container Registry
```bash
az acr create --resource-group omnix-rg --name omnixregistry --sku Basic
```

#### Step 3: Build Image
```bash
docker build -f docker/Dockerfile -t omnixregistry.azurecr.io/omnix-api:latest .
docker push omnixregistry.azurecr.io/omnix-api:latest
```

#### Step 4: Deploy Container Instance
```bash
az container create \
  --resource-group omnix-rg \
  --name omnix-api \
  --image omnixregistry.azurecr.io/omnix-api:latest \
  --registry-login-server omnixregistry.azurecr.io \
  --registry-username <username> \
  --registry-password <password> \
  --cpu 2 --memory 4 \
  --environment-variables \
    DATABASE_URL="postgresql://..." \
    OPENAI_API_KEY="sk-..." \
  --ports 80 443 \
  --protocol TCP
```

### Kubernetes Deployment

#### Step 1: Create Deployment YAML

Create `k8s/deployment.yaml`:
```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: omnix-api
  labels:
    app: omnix
spec:
  replicas: 3
  selector:
    matchLabels:
      app: omnix
  template:
    metadata:
      labels:
        app: omnix
    spec:
      containers:
      - name: api
        image: omnixregistry.azurecr.io/omnix-api:latest
        ports:
        - containerPort: 8000
        env:
        - name: DATABASE_URL
          valueFrom:
            secretKeyRef:
              name: omnix-secrets
              key: database-url
        - name: OPENAI_API_KEY
          valueFrom:
            secretKeyRef:
              name: omnix-secrets
              key: openai-key
        livenessProbe:
          httpGet:
            path: /health
            port: 8000
          initialDelaySeconds: 30
          periodSeconds: 10
        readinessProbe:
          httpGet:
            path: /health
            port: 8000
          initialDelaySeconds: 10
          periodSeconds: 5
        resources:
          requests:
            memory: "1Gi"
            cpu: "500m"
          limits:
            memory: "4Gi"
            cpu: "2000m"
---
apiVersion: v1
kind: Service
metadata:
  name: omnix-service
spec:
  selector:
    app: omnix
  ports:
  - protocol: TCP
    port: 80
    targetPort: 8000
  type: LoadBalancer
```

#### Step 2: Deploy to Kubernetes

```bash
# Create namespace
kubectl create namespace omnix

# Create secrets
kubectl create secret generic omnix-secrets \
  --from-literal=database-url="postgresql://..." \
  --from-literal=openai-key="sk-..." \
  -n omnix

# Deploy
kubectl apply -f k8s/deployment.yaml -n omnix

# Check status
kubectl get pods -n omnix
kubectl get svc -n omnix
```

#### Step 3: Scale Deployment

```bash
kubectl scale deployment omnix-api --replicas=5 -n omnix
```

#### Step 4: Monitor

```bash
kubectl logs -f deployment/omnix-api -n omnix
kubectl describe pod <pod-name> -n omnix
```

---

## Manual Server Deployment

### Ubuntu 20.04 / 22.04

#### Step 1: Install Dependencies

```bash
# Update system
sudo apt-get update && sudo apt-get upgrade -y

# Install Python and tools
sudo apt-get install -y python3.11 python3-pip python3-venv

# Install PostgreSQL
sudo apt-get install -y postgresql postgresql-contrib

# Install Redis
sudo apt-get install -y redis-server

# Install NGINX
sudo apt-get install -y nginx

# Install Supervisor (for process management)
sudo apt-get install -y supervisor
```

#### Step 2: Setup Application

```bash
# Create app directory
sudo mkdir -p /opt/omnix
cd /opt/omnix

# Clone repository
git clone <repo-url> .

# Create virtual environment
python3.11 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Create .env file
cp .env.example .env
# Edit with production values
nano .env

# Create application user
sudo useradd -r omnix
sudo chown -R omnix:omnix /opt/omnix
```

#### Step 3: Setup PostgreSQL

```bash
# Connect to PostgreSQL
sudo -u postgres psql

# Create database and user
CREATE USER omnix_user WITH PASSWORD 'strong_password';
CREATE DATABASE omnix OWNER omnix_user;
ALTER ROLE omnix_user SET client_encoding TO 'utf8';
ALTER ROLE omnix_user SET default_transaction_isolation TO 'read committed';

# Exit
\q

# Run migrations
cd /opt/omnix
source venv/bin/activate
alembic upgrade head
```

#### Step 4: Setup Supervisor

Create `/etc/supervisor/conf.d/omnix.conf`:

```ini
[program:omnix-api]
directory=/opt/omnix
command=/opt/omnix/venv/bin/python -m uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4
user=omnix
autostart=true
autorestart=true
redirect_stderr=true
stdout_logfile=/var/log/omnix/api.log

[program:omnix-worker]
directory=/opt/omnix
command=/opt/omnix/venv/bin/celery -A workers.tasks worker --loglevel=info
user=omnix
autostart=true
autorestart=true
redirect_stderr=true
stdout_logfile=/var/log/omnix/worker.log

[program:omnix-beat]
directory=/opt/omnix
command=/opt/omnix/venv/bin/celery -A workers.tasks beat --loglevel=info
user=omnix
autostart=true
autorestart=true
redirect_stderr=true
stdout_logfile=/var/log/omnix/beat.log
```

```bash
# Create log directory
sudo mkdir -p /var/log/omnix
sudo chown omnix:omnix /var/log/omnix

# Update Supervisor
sudo supervisorctl reread
sudo supervisorctl update
sudo supervisorctl restart omnix:*
```

#### Step 5: Configure NGINX

Create `/etc/nginx/sites-available/omnix`:

```nginx
upstream omnix {
    server 127.0.0.1:8000;
}

server {
    listen 80;
    server_name your_domain.com;

    # Redirect HTTP to HTTPS
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name your_domain.com;

    ssl_certificate /etc/letsencrypt/live/your_domain.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/your_domain.com/privkey.pem;

    # Security headers
    add_header Strict-Transport-Security "max-age=31536000" always;
    add_header X-Frame-Options "SAMEORIGIN" always;
    add_header X-Content-Type-Options "nosniff" always;

    # Logging
    access_log /var/log/nginx/omnix-access.log;
    error_log /var/log/nginx/omnix-error.log;

    location / {
        proxy_pass http://omnix;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    location /ws {
        proxy_pass http://omnix;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
    }
}
```

```bash
# Enable site
sudo ln -s /etc/nginx/sites-available/omnix /etc/nginx/sites-enabled/

# Test NGINX
sudo nginx -t

# Restart NGINX
sudo systemctl restart nginx
```

#### Step 6: Setup SSL with Let's Encrypt

```bash
sudo apt-get install -y certbot python3-certbot-nginx

sudo certbot certonly --nginx -d your_domain.com
```

#### Step 7: Monitor Processes

```bash
# Check status
sudo supervisorctl status

# View logs
tail -f /var/log/omnix/api.log
tail -f /var/log/omnix/worker.log

# Check NGINX
sudo nginx -s reload
```

---

## Scaling Strategy

### 1. Horizontal Scaling (Add More Servers)

```
Load Balancer
    |
    ├─ Server 1 (API + Cache)
    ├─ Server 2 (API + Cache)
    ├─ Server 3 (API + Cache)
    └─ Server 4 (API + Cache)
        |
        └─ Shared Database + Queue
```

### 2. Auto-Scaling Rules

Set up auto-scaling based on:
- CPU usage > 80%
- Memory usage > 85%
- Queue length > 100
- Response time > 2s

### 3. Load Balancer Configuration

```
Health Check: /health (every 30s)
Timeout: 60s
Failed checks before removal: 3
Min healthy: 2 servers
Max servers: 10
```

---

## Monitoring & Maintenance

### Health Checks

```bash
# API Health
curl http://localhost:8000/health

# Database
psql -U omnix_user -d omnix -c "SELECT NOW();"

# Redis
redis-cli ping

# NGINX
curl -I http://localhost:80
```

### Log Analysis

```bash
# API logs
tail -f /var/log/omnix/api.log

# NGINX logs
tail -f /var/log/nginx/omnix-access.log

# System logs
journalctl -u omnix -f
```

### Metrics

```bash
# CPU usage
top
vmstat 1 10

# Memory usage
free -h

# Disk usage
df -h

# Network
netstat -i
```

---

## Backup & Recovery

### Database Backup

```bash
# Full backup
pg_dump omnix > omnix_backup.sql

# Scheduled backup (cron)
0 2 * * * pg_dump omnix | gzip > /backups/omnix_$(date +\%Y\%m\%d).sql.gz
```

### Database Restore

```bash
psql omnix < omnix_backup.sql
```

### Redis Persistence

Redis snapshots are automatically saved to `/var/lib/redis/dump.rdb`

---

## Security Hardening

### 1. Firewall Rules

```bash
sudo ufw allow 22/tcp      # SSH
sudo ufw allow 80/tcp      # HTTP
sudo ufw allow 443/tcp     # HTTPS
sudo ufw enable
```

### 2. Update Regularly

```bash
sudo apt-get update
sudo apt-get upgrade
sudo pip install --upgrade -r requirements.txt
```

### 3. Secrets Management

Use environment variables for:
- API keys
- Database credentials
- JWT secret
- SSL certificates

Never commit secrets to git!

---

## Performance Tuning

### PostgreSQL
```sql
-- Increase connections
max_connections = 200

-- Increase buffer
shared_buffers = 256MB
effective_cache_size = 1GB

-- Increase work memory
work_mem = 4MB
```

### Redis
```
maxmemory 2gb
maxmemory-policy allkeys-lru
```

### NGINX
```nginx
worker_processes auto;
worker_connections 10000;
```

---

## CI/CD Pipeline

### GitHub Actions Example

`.github/workflows/deploy.yml`:
```yaml
name: Deploy to Azure

on:
  push:
    branches: [main]

jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      
      - name: Build Docker image
        run: |
          docker build -f docker/Dockerfile -t omnixregistry.azurecr.io/omnix:latest .
          
      - name: Push to Azure
        run: |
          docker login -u ${{ secrets.REGISTRY_USERNAME }} \
            -p ${{ secrets.REGISTRY_PASSWORD }} \
            omnixregistry.azurecr.io
          docker push omnixregistry.azurecr.io/omnix:latest
      
      - name: Deploy
        run: |
          kubectl set image deployment/omnix-api \
            omnix=omnixregistry.azurecr.io/omnix:latest
```

---

## Troubleshooting

### API won't start
```bash
# Check logs
docker-compose logs api

# Test database connection
python -c "from app.database import engine; engine.execute('SELECT 1')"
```

### High memory usage
```bash
# Check processes
ps aux | sort -b -k6 -rh

# Restart worker
sudo supervisorctl restart omnix-worker
```

### Database connection errors
```bash
# Test connection
psql -h localhost -U omnix_user -d omnix

# Check pg_hba.conf
sudo nano /etc/postgresql/*/main/pg_hba.conf
```

---

## Support

- Documentation: /docs
- Issues: GitHub Issues
- Email: support@omnix.dev
