"""
Main FastAPI Application
Context-Aware Multi-Agent Academic Assistant using MCP
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.utils.database import init_db
from app.routes import health_router, queries_router, agents_router, conversation_router
import logging
import sys

# Configure logging with enhanced format
log_format = '[%(asctime)s] [%(name)s] [%(levelname)s] %(message)s'
logging.basicConfig(
    level=logging.DEBUG,
    format=log_format,
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler('backend.log', mode='a')
    ]
)

# Get root logger and set to INFO to avoid too much noise from dependencies
logging.getLogger().setLevel(logging.INFO)

# Suppress verbose file watching logs
logging.getLogger("watchfiles").setLevel(logging.WARNING)
logging.getLogger("watchfiles.main").setLevel(logging.WARNING)

# Set our application loggers to DEBUG for detailed diagnostics
logging.getLogger("app.routes").setLevel(logging.DEBUG)
logging.getLogger("app.services").setLevel(logging.DEBUG)
logging.getLogger("app.utils").setLevel(logging.DEBUG)

logger = logging.getLogger(__name__)
logger.debug("Logging system initialized")

# Create FastAPI app
app = FastAPI(
    title="Context-Aware MCP Academic Assistant",
    description="A professional multi-agent academic assistant using Model Context Protocol",
    version="1.0.0",
    docs_url="/api/docs",
    openapi_url="/api/openapi.json"
)

# Add CORS middleware
allowed_origins = [
    settings.frontend_url,
    settings.frontend_prod_url,
    "http://localhost:3000",
    "http://localhost:5173",
    "http://127.0.0.1:5173",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

logger.info(f"CORS enabled for: {', '.join(allowed_origins)}")

# Initialize database
@app.on_event("startup")
async def startup_event():
    """Initialize database and log startup information."""
    try:
        init_db()
        logger.info("[OK] Database initialized")
        
        # Check LLM configuration
        from app.utils.llm_client import llm_client
        if llm_client.client:
            logger.info("[OK] Gemini LLM client initialized")
        else:
            logger.warning("[WARNING] Gemini LLM client not configured - set GEMINI_API_KEY")
        
        logger.info("[OK] Application startup complete")
        
    except Exception as e:
        logger.error(f"[ERROR] Error during startup: {str(e)}")
        logger.error("\n" + "="*70)
        logger.error("DATABASE CONNECTION ERROR")
        logger.error("="*70)
        
        from app.config import settings
        logger.error(f"\nDatabase URL: {settings.database_url}")
        
        if "postgresql" in settings.database_url.lower():
            logger.error("\n[WARNING] Using PostgreSQL!")
            logger.error("   PostgreSQL connection failed.")
            logger.error("   Options:")
            logger.error("   1. Start PostgreSQL server")
            logger.error("   2. Verify credentials in .env file")
            logger.error("   3. Or switch to SQLite: DATABASE_URL=sqlite:///./mcp_academic.db")
        elif "sqlite" in settings.database_url.lower():
            logger.error("\n[WARNING] SQLite connection failed!")
            logger.error("   This usually means a permission issue.")
            logger.error("   Make sure you have write permissions in the project directory.")
            logger.error("   Try:")
            logger.error("   - python backend/setup_sqlite.py")
        
        logger.error("="*70 + "\n")
        raise


@app.on_event("shutdown")
async def shutdown_event():
    """Clean up resources on shutdown."""
    from app.utils.database import close_db
    close_db()
    logger.info("Application shutdown complete")


# Include routers
app.include_router(health_router)
app.include_router(queries_router)
app.include_router(agents_router)
app.include_router(conversation_router)

logger.info("[OK] All routes registered")


# Root endpoint
@app.get("/", tags=["Root"])
async def root():
    """Root endpoint with API information."""
    return {
        "name": "Context-Aware MCP Academic Assistant",
        "version": "1.0.0",
        "status": "running",
        "documentation": "/api/docs",
        "endpoints": {
            "health": "/api/v1/health",
            "agents": "/api/v1/agents",
            "queries": "/api/v1/queries",
            "conversation": "/api/v1/conversation"
        }
    }


@app.get("/api/v1/", tags=["API"])
async def api_root():
    """API v1 root endpoint."""
    return {
        "version": "1.0.0",
        "title": "Context-Aware MCP Academic Assistant API",
        "paths": {
            "agents": "/api/v1/agents",
            "queries": "/api/v1/queries",
            "conversation": "/api/v1/conversation",
            "health": "/api/v1/health"
        }
    }


# Error handlers
@app.exception_handler(Exception)
async def general_exception_handler(request, exc):
    """Global exception handler."""
    logger.error(f"Unhandled exception: {str(exc)}")
    return {
        "error": "Internal server error",
        "message": str(exc) if settings.debug else "An error occurred"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        app,
        host=settings.backend_host,
        port=settings.backend_port,
        reload=settings.debug
    )
