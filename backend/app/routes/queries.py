"""
Academic Query Routes
"""
from fastapi import APIRouter, Depends, HTTPException, Query, UploadFile, File, Form
from pydantic import BaseModel
from sqlalchemy.orm import Session
from app.utils.database import get_db
from app.models.schemas import AcademicQueryCreate, AcademicQueryResponse
from app.services import AcademicQueryService, MCPAgentService
import logging
import json
from io import BytesIO

router = APIRouter(prefix="/api/v1/queries", tags=["queries"])
logger = logging.getLogger(__name__)


class OrchestrationQueryResponse(BaseModel):
    """Response model for orchestrated query."""
    response: str
    agent_used: str
    agent_selected_confidence: float
    agent_selection_reason: str
    success: bool
    error: str = None


@router.post("/orchestrated")
async def execute_orchestrated_query(
    query: str = Form(...),
    context: str = Form(default=""),
    user_id: int = Form(default=1),
    has_file: str = Form(default="false"),
    file: UploadFile = File(None),
    db: Session = Depends(get_db)
):
    """
    Execute a query with intelligent agent orchestration.
    Supports file uploads for document analysis.
    
    - **query**: The user's query or question
    - **context**: Optional context information
    - **user_id**: ID of the user (defaults to 1)
    - **has_file**: Whether a file is attached
    - **file**: Optional uploaded file (PDF, TXT, etc.)
    """
    try:
        # Parse has_file boolean
        has_file_bool = has_file.lower() == 'true'
        
        # Extract file content if provided
        file_content = ""
        file_name = ""
        if file and has_file_bool:
            file_name = file.filename
            file_bytes = await file.read()
            
            logger.info(f"[ORCHESTRATED QUERY] File uploaded: {file_name}, Size: {len(file_bytes)} bytes")
            
            try:
                # Try to parse PDF
                if file_name.lower().endswith('.pdf'):
                    logger.info(f"[ORCHESTRATED QUERY] Parsing PDF file: {file_name}")
                    from pypdf import PdfReader
                    pdf_reader = PdfReader(BytesIO(file_bytes))
                    file_content = ""
                    for page_num, page in enumerate(pdf_reader.pages, 1):
                        text = page.extract_text()
                        file_content += f"--- Page {page_num} ---\n{text}\n"
                    logger.info(f"[ORCHESTRATED QUERY] PDF extracted: {len(file_content)} characters from {len(pdf_reader.pages)} pages")
                else:
                    # Try to decode as text
                    file_content = file_bytes.decode('utf-8', errors='ignore')
                    logger.info(f"[ORCHESTRATED QUERY] Text file decoded: {len(file_content)} characters")
            except Exception as e:
                logger.error(f"[ORCHESTRATED QUERY] Error parsing file: {type(e).__name__}: {str(e)}")
                file_content = f"[Error reading file: {str(e)}]"
        
        logger.info(f"[ORCHESTRATED QUERY] Received request: query='{query}', context='{context}', user_id={user_id}, has_file={has_file_bool}, file={file_name}")
        
        if not query or not query.strip():
            logger.error("[ORCHESTRATED QUERY] Empty query received")
            raise HTTPException(status_code=400, detail="Query cannot be empty")
        
        # Combine file content with context if file was provided
        enriched_context = context
        if file_content:
            enriched_context = f"FILE: {file_name}\n\n{file_content}\n\n--- END FILE CONTENT ---\n\nAdditional context: {context}"
        
        logger.info(f"[ORCHESTRATED QUERY] Executing orchestrated query service with enriched context")
        result = await MCPAgentService.execute_orchestrated_query(
            db=db,
            user_id=user_id,
            query=query,
            context=enriched_context,
            has_file=has_file_bool
        )
        
        logger.info(f"[ORCHESTRATED QUERY] Result: agent_used={result.get('agent_used')}, success={result.get('success')}")
        
        if not result.get("success"):
            logger.error(f"[ORCHESTRATED QUERY] Service returned error: {result.get('error')}")
        
        response_data = {
            "response": result.get("response", ""),
            "agent_used": result.get("agent_used"),
            "agent_selected_confidence": result.get("agent_selected_confidence", 0.0),
            "agent_selection_reason": result.get("agent_selection_reason", ""),
            "success": result.get("success", False),
            "error": result.get("error"),
            "file_analyzed": file_name if file_content else None
        }
        
        logger.info(f"[ORCHESTRATED QUERY] Returning response")
        return response_data
        
    except Exception as e:
        logger.error(f"[ORCHESTRATED QUERY] Unexpected error: {type(e).__name__}: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/", response_model=AcademicQueryResponse)
async def create_academic_query(
    user_id: int,
    query_text: str,
    agent_type: str,
    context: str = None,
    db: Session = Depends(get_db)
):
    """
    Create and process academic query.
    
    - **user_id**: ID of the user asking the query
    - **query_text**: The academic question or query
    - **agent_type**: Type of agent to use (research_assistant, academic_advisor, etc.)
    - **context**: Optional context for better response
    """
    try:
        query = await AcademicQueryService.create_query(
            db=db,
            user_id=user_id,
            query_text=query_text,
            agent_type=agent_type,
            context=context
        )
        return query
    except Exception as e:
        logger.error(f"Error creating query: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{query_id}", response_model=AcademicQueryResponse)
async def get_query(query_id: int, db: Session = Depends(get_db)):
    """Get specific academic query."""
    query = AcademicQueryService.get_query(db, query_id)
    if not query:
        raise HTTPException(status_code=404, detail="Query not found")
    return query


@router.get("/user/{user_id}")
async def get_user_queries(
    user_id: int,
    limit: int = Query(50, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """Get all queries for a user."""
    queries = AcademicQueryService.get_user_queries(db, user_id, limit)
    return {
        "user_id": user_id,
        "count": len(queries),
        "queries": queries
    }


@router.post("/{query_id}/rate")
async def rate_query(
    query_id: int,
    rating: int = Query(..., ge=1, le=5),
    db: Session = Depends(get_db)
):
    """Rate a query response (1-5 stars)."""
    query = AcademicQueryService.rate_query(db, query_id, rating)
    if not query:
        raise HTTPException(status_code=404, detail="Query not found")
    return {
        "query_id": query_id,
        "rating": query.rating,
        "message": "Rating saved successfully"
    }
