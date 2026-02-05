"""
Conversation Routes
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.utils.database import get_db
from app.models.schemas import ConversationHistoryResponse
from app.services import ConversationService
import logging

router = APIRouter(prefix="/api/v1/conversation", tags=["conversation"])
logger = logging.getLogger(__name__)


@router.post("/session/new")
async def create_conversation_session():
    """Create a new conversation session."""
    logger.info(f"[CONVERSATION_ROUTE] POST /session/new called")
    session_id = ConversationService.create_session()
    logger.info(f"[CONVERSATION_ROUTE] New session created: {session_id}, returning response")
    return {
        "session_id": session_id,
        "message": "Conversation session created successfully"
    }


@router.post("/message")
async def save_conversation_message(
    user_id: int,
    session_id: str,
    message_type: str,
    message_content: str,
    db: Session = Depends(get_db)
):
    """Save a message to conversation history."""
    
    logger.info(f"[CONVERSATION_ROUTE] POST /message called: user_id={user_id}, session_id={session_id}, message_type={message_type}")
    logger.info(f"[CONVERSATION_ROUTE] Message content length: {len(message_content)}")
    
    if message_type not in ["user", "assistant"]:
        logger.warning(f"[CONVERSATION_ROUTE] Invalid message_type: {message_type}")
        raise HTTPException(
            status_code=400,
            detail="message_type must be 'user' or 'assistant'"
        )
    
    try:
        logger.info(f"[CONVERSATION_ROUTE] Calling ConversationService.save_message()")
        message = ConversationService.save_message(
            db=db,
            user_id=user_id,
            session_id=session_id,
            message_type=message_type,
            message_content=message_content
        )
        logger.info(f"[CONVERSATION_ROUTE] Message saved successfully, returning response")
        return {
            "id": message.id,
            "session_id": session_id,
            "message_type": message_type,
            "saved_at": message.created_at
        }
    except Exception as e:
        logger.error(f"[CONVERSATION_ROUTE] ERROR saving message: {type(e).__name__}: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/session/{session_id}/history")
async def get_conversation_history(
    session_id: str,
    limit: int = Query(100, ge=1, le=500),
    db: Session = Depends(get_db)
):
    """Get conversation history for a session."""
    logger.info(f"[CONVERSATION_ROUTE] GET /session/{session_id}/history called: limit={limit}")
    history = ConversationService.get_session_history(db, session_id, limit)
    logger.info(f"[CONVERSATION_ROUTE] Returning {len(history)} messages for session {session_id}")
    return {
        "session_id": session_id,
        "message_count": len(history),
        "messages": history
    }
