"""
Omnix: God-level AI Agent Platform
Main Application Entry Point

This application provides a comprehensive AI agent system with:
- Multi-tier memory architecture
- Real-time tool orchestration
- Advanced agent intelligence
- Continuous learning and adaptation
"""

import logging
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import asyncio

from app.config import get_settings
from app.routes_omnix import router as omnix_router
from app.tools import get_tool_manager
from app.advanced_memory import get_advanced_memory_system
from app.state_manager import get_state_manager
from app.mcp_server import get_mcp_server
from app.god_level_omnix import get_omnix_system, initialize_omnix_system

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


# Lifespan context manager
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Handle startup and shutdown"""
    
    # Startup
    logger.info("🚀 Starting Omnix Agent Platform...")
    
    try:
        # Initialize all systems
        mcp_server = get_mcp_server()
        logger.info("✅ MCP Server initialized")
        
        memory_system = get_memory_system()
        logger.info("✅ Memory System initialized")
        
        state_manager = get_state_manager()
        logger.info("✅ State Manager initialized")
        
        tool_manager = get_tool_manager()
        logger.info("✅ Tool Manager initialized")
        
        orchestrator = get_orchestrator()
        logger.info("✅ Agent Orchestrator initialized")
        
        controller = get_controller()
        logger.info("✅ Multi-Agent Controller initialized")
        
        logger.info("✅✅✅ All systems ready!")
    
    except Exception as e:
        logger.error(f"❌ Startup error: {e}")
        raise
    
    yield
    
    # Shutdown
    logger.info("🛑 Shutting down Omnix Agent Platform...")


# Create FastAPI app
settings = get_settings()

app = FastAPI(
    title="Omnix - God-level AI Agent Platform",
    description="Advanced AI agent system with intelligence, tools, and memory",
    version="1.0.0",
    lifespan=lifespan,
)


# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Custom middleware for logging
@app.middleware("http")
async def log_requests(request: Request, call_next):
    """Log all requests"""
    logger.info(f"📨 {request.method} {request.url.path}")
    
    try:
        response = await call_next(request)
        logger.info(f"✅ {request.method} {request.url.path} - {response.status_code}")
        return response
    except Exception as e:
        logger.error(f"❌ {request.method} {request.url.path} - Error: {e}")
        raise


# Include routers
app.include_router(omnix_router)


# Error handlers
@app.exception_handler(Exception)
async def generic_exception_handler(request: Request, exc: Exception):
    """Handle generic exceptions"""
    logger.error(f"Uncaught exception: {exc}")
    return JSONResponse(
        status_code=500,
        content={"detail": str(exc)},
    )


# Health check endpoint (root)
@app.get("/", tags=["health"])
async def root():
    """Root endpoint"""
    return {
        "name": "Omnix",
        "status": "ready",
        "version": "1.0.0",
        "platform": "God-level AI Agent System",
    }


# Status endpoint
@app.get("/status", tags=["health"])
async def status():
    """Get platform status"""
    try:
        orchestrator = get_orchestrator()
        tool_manager = get_tool_manager()
        memory_system = get_memory_system()
        mcp_server = get_mcp_server()
        
        return {
            "status": "operational",
            "systems": {
                "orchestrator": "ready",
                "tools": {
                    "count": len(tool_manager.discover_tools()),
                    "status": "ready",
                },
                "memory": "ready",
                "mcp_server": mcp_server.health_check(),
            },
            "version": "1.0.0",
        }
    except Exception as e:
        logger.error(f"Status check error: {e}")
        return {"status": "error", "error": str(e)}


# Startup event
@app.on_event("startup")
async def startup_event():
    """Run on startup"""
    logger.info("🚀 Omnix God-Level Platform starting up...")
    
    try:
        # Initialize god-level system
        logger.info("✅ Initializing God-Level System...")
        await initialize_omnix_system()
        logger.info("✅ God-Level System ready!")
        
    except Exception as e:
        logger.error(f"Startup error: {e}")
        raise


# Shutdown event
@app.on_event("shutdown")
async def shutdown_event():
    """Run on shutdown"""
    logger.info("🛑 Omnix Agent Platform shutting down...")


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG,
        log_level="info",
    )
