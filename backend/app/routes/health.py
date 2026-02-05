"""
Health Check and Status Routes
"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.utils.database import get_db
import logging

router = APIRouter(prefix="/api/v1/health", tags=["health"])
logger = logging.getLogger(__name__)


@router.get("/",tags=["Health"])
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "message": "Context-Aware MCP Academic Assistant is running"
    }


@router.get("/db", tags=["Health"])
async def database_health(db: Session = Depends(get_db)):
    """Database health check."""
    try:
        db.execute("SELECT 1")
        return {
            "status": "healthy",
            "database": "connected"
        }
    except Exception as e:
        logger.error(f"Database health check failed: {str(e)}")
        return {
            "status": "unhealthy",
            "database": "disconnected",
            "error": str(e)
        }


@router.get("/llm", tags=["Health"])
async def llm_health():
    """LLM service health check."""
    from app.utils.llm_client import llm_client
    
    if llm_client.client:
        return {
            "status": "healthy",
            "llm_service": "available",
            "model": "gemini-pro"
        }
    else:
        return {
            "status": "warning",
            "llm_service": "not_configured",
            "message": "Please set GEMINI_API_KEY in .env file"
        }
