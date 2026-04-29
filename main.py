"""
Main FastAPI Application - Omnix Agent
Universal AI Assistant for local development
"""

from fastapi import FastAPI, Request
from fastapi import HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.staticfiles import StaticFiles
from sqlalchemy import text
from contextlib import asynccontextmanager
import os
from app.config import settings
from app.database import init_db, SessionLocal, Base
from app.models.user import User
from app.models.conversation import Conversation
from app.models.message import Message
from app.models.booking import Booking
from app.models.api_key import APIKey
from app.models.service_provider import ServiceProvider
from app.models.audit_log import AuditLog
from app.api import router as api_router
import logging
from datetime import datetime

# Configure logging
logging.basicConfig(
    level=settings.LOG_LEVEL,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan context manager"""
    # Startup
    logger.info(f"🚀 Starting Omnix Agent ({settings.ENVIRONMENT})...")
    logger.info(f"📊 Database: {settings.DATABASE_URL}")
    logger.info(f"🌐 Server: http://{settings.HOST}:{settings.PORT}")
    
    try:
        # Initialize database
        init_db()
        logger.info("✅ Database initialized")
        
        logger.info("✅ Omnix Agent ready!")
    except Exception as e:
        logger.error(f"❌ Failed to start agent: {e}", exc_info=True)
        raise
    
    yield
    
    # Shutdown
    logger.info("🛑 Omnix Agent shutting down...")


# Create FastAPI app
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="Universal AI Assistant that handles any user request",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Add GZIP middleware
app.add_middleware(GZipMiddleware, minimum_size=1000)


# Custom middleware for logging
@app.middleware("http")
async def log_requests(request: Request, call_next):
    """Log all HTTP requests"""
    start_time = datetime.now()
    
    try:
        response = await call_next(request)
    except Exception as e:
        logger.error(f"Request error: {e}", exc_info=True)
        raise
    
    process_time = (datetime.now() - start_time).total_seconds()
    
    logger.info(
        f"📝 {request.method} {request.url.path} → {response.status_code} "
        f"({process_time:.3f}s)"
    )
    
    return response


# Include API routers
app.include_router(api_router)


# Root endpoint - Served by static files (index.html)
# @app.get("/", tags=["app"])
# async def root():
#     """Root endpoint - Served by chat UI"""
#     return {
#         "app": settings.APP_NAME,
#         "version": settings.APP_VERSION,
#         "environment": settings.ENVIRONMENT,
#         "status": "🟢 operational",
#         "docs": "/docs",
#         "health": "/health"
#     }


# Health check endpoint
@app.get("/health", tags=["health"])
async def health_check():
    """Check API health"""
    return {
        "status": "healthy",
        "app": settings.APP_NAME,
        "timestamp": datetime.utcnow().isoformat()
    }


# Ready endpoint for kubernetes
@app.get("/ready", tags=["health"])
async def readiness_check():
    """Check if API is ready"""
    try:
        db = SessionLocal()
        db.execute(text("SELECT 1"))
        db.close()
        return {"ready": True}
    except Exception as e:
        logger.error(f"Readiness check failed: {e}")
        raise HTTPException(status_code=503, detail={"ready": False, "error": str(e)})


# Mount static files (Chat UI) - MUST be after all routes
static_dir = os.path.join(os.path.dirname(__file__), "static")
if os.path.exists(static_dir):
    app.mount("/", StaticFiles(directory=static_dir, html=True), name="static")
    logger.info(f"✓ Static files mounted from {static_dir}")


if __name__ == "__main__":
    import uvicorn
    
    logger.info(f"Starting server on {settings.HOST}:{settings.PORT}")
    
    uvicorn.run(
        "main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG,
        log_level=settings.LOG_LEVEL.lower()
    )

