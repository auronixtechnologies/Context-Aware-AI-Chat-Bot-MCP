"""
Service Layer for Business Logic
"""
from sqlalchemy.orm import Session
from app.models.models import AcademicQuery, ConversationHistory
from app.utils.llm_client import llm_client
from app.utils.mcp_handler import mcp_handler
from app.utils.query_orchestrator import query_orchestrator
from datetime import datetime
import logging
import uuid

logger = logging.getLogger(__name__)


class AcademicQueryService:
    """Service for handling academic queries and responses."""
    
    @staticmethod
    async def create_query(
        db: Session,
        user_id: int,
        query_text: str,
        agent_type: str,
        context: str = None
    ) -> AcademicQuery:
        """Create and process academic query."""
        
        # Generate response using Gemini
        response_text = await llm_client.generate_response(
            prompt=query_text,
            context=context,
            temperature=0.7
        )
        
        # Create query record
        query = AcademicQuery(
            user_id=user_id,
            query_text=query_text,
            agent_type=agent_type,
            response_text=response_text,
            context=context
        )
        
        db.add(query)
        db.commit()
        db.refresh(query)
        
        logger.info(f"Query created: {query.id} for user: {user_id}")
        return query
    
    @staticmethod
    def get_query(db: Session, query_id: int) -> AcademicQuery:
        """Get specific query."""
        return db.query(AcademicQuery).filter(AcademicQuery.id == query_id).first()
    
    @staticmethod
    def get_user_queries(db: Session, user_id: int, limit: int = 50) -> list:
        """Get all queries for a user."""
        return db.query(AcademicQuery).filter(
            AcademicQuery.user_id == user_id
        ).order_by(AcademicQuery.created_at.desc()).limit(limit).all()
    
    @staticmethod
    def rate_query(db: Session, query_id: int, rating: int) -> AcademicQuery:
        """Rate a query response."""
        query = db.query(AcademicQuery).filter(AcademicQuery.id == query_id).first()
        if query:
            query.rating = max(1, min(5, rating))  # Ensure 1-5 range
            db.commit()
            db.refresh(query)
        return query


class ConversationService:
    """Service for managing conversation history."""
    
    @staticmethod
    def create_session() -> str:
        """Create new conversation session."""
        session_id = str(uuid.uuid4())
        logger.info(f"[CONVERSATION] Created new session: {session_id}")
        return session_id
    
    @staticmethod
    def save_message(
        db: Session,
        user_id: int,
        session_id: str,
        message_type: str,
        message_content: str
    ) -> ConversationHistory:
        """Save conversation message."""
        try:
            logger.info(f"[CONVERSATION] Saving message: user_id={user_id}, session_id={session_id}, type={message_type}, content_length={len(message_content)}")
            
            message = ConversationHistory(
                user_id=user_id,
                session_id=session_id,
                message_type=message_type,
                message_content=message_content
            )
            
            db.add(message)
            logger.info(f"[CONVERSATION] Message added to session, committing...")
            db.commit()
            db.refresh(message)
            logger.info(f"[CONVERSATION] Message saved successfully with id={message.id}")
            
            return message
        except Exception as e:
            logger.error(f"[CONVERSATION] ERROR saving message: {type(e).__name__}: {str(e)}", exc_info=True)
            raise
    
    @staticmethod
    def get_session_history(
        db: Session,
        session_id: str,
        limit: int = 100
    ) -> list:
        """Get conversation history for a session."""
        try:
            logger.info(f"[CONVERSATION] Retrieving history for session: {session_id}, limit={limit}")
            
            messages = db.query(ConversationHistory).filter(
                ConversationHistory.session_id == session_id
            ).order_by(ConversationHistory.created_at.asc()).limit(limit).all()
            
            logger.info(f"[CONVERSATION] Retrieved {len(messages)} messages for session {session_id}")
            return messages
        except Exception as e:
            logger.error(f"[CONVERSATION] ERROR retrieving history: {type(e).__name__}: {str(e)}", exc_info=True)
            raise


class MCPAgentService:
    """Service for MCP agent operations."""
    
    @staticmethod
    async def execute_orchestrated_query(
        db: Session,
        user_id: int,
        query: str,
        context: str = None,
        has_file: bool = False
    ) -> dict:
        """
        Execute a query with intelligent agent orchestration.
        The system automatically determines which agent is best suited for the query.
        
        Args:
            db: Database session
            user_id: ID of the user making the query
            query: The user's query text
            context: Optional context information
            has_file: Whether a file is attached
            
        Returns:
            Dictionary with response, agent info, and metadata
        """
        try:
            logger.info(f"[ORCHESTRATED] Step 1: Starting orchestration for query: '{query[:50]}'...")
            
            # Use orchestrator to determine best agent
            logger.info(f"[ORCHESTRATED] Step 2: Calling orchestrator.determine_best_agent()")
            agent_type, confidence, metadata = query_orchestrator.determine_best_agent(
                query=query,
                has_file=has_file,
                context=context
            )
            logger.info(f"[ORCHESTRATED] Step 3: Orchestrator selected agent: {agent_type} (confidence: {confidence})")
            
            # Execute the agent task
            logger.info(f"[ORCHESTRATED] Step 4: Executing agent task with agent {agent_type}")
            result = await MCPAgentService.execute_agent_task(
                db=db,
                user_id=user_id,
                agent_type=agent_type,
                task=query,
                context=context
            )
            logger.info(f"[ORCHESTRATED] Step 5: Agent task completed. Success: {result.get('success')}")
            
            # Add orchestration metadata to result
            result["agent_used"] = agent_type
            result["agent_selected_confidence"] = confidence
            result["agent_selection_reason"] = query_orchestrator.explain_routing(agent_type, metadata)
            result["routing_metadata"] = metadata
            
            logger.info(f"[ORCHESTRATED] Step 6: Returning final result")
            return result
            
        except Exception as e:
            logger.error(f"[ORCHESTRATED] ERROR in orchestrated query execution: {type(e).__name__}: {str(e)}", exc_info=True)
            return {
                "success": False,
                "error": str(e),
                "agent_used": "error_handler"
            }
    
    @staticmethod
    async def execute_agent_task(
        db: Session,
        user_id: int,
        agent_type: str,
        task: str,
        context: str = None,
        parameters: dict = None
    ) -> dict:
        """Execute task using MCP agent."""
        
        try:
            logger.info(f"[AGENT_TASK] Agent: {agent_type}, Task: '{task[:50]}'...")
            
            # Get agent configuration
            logger.info(f"[AGENT_TASK] Getting agent configuration for {agent_type}")
            agent = mcp_handler.get_agent(agent_type)
            if not agent:
                error_msg = f"Agent type '{agent_type}' not found"
                logger.error(f"[AGENT_TASK] {error_msg}")
                return {
                    "success": False,
                    "error": error_msg
                }
            
            logger.info(f"[AGENT_TASK] Agent found: {agent.get('name')}")
            
            # Execute task through MCP handler
            logger.info(f"[AGENT_TASK] Executing task through MCP handler")
            result = await mcp_handler.execute_agent_task(
                agent_type=agent_type,
                task=task,
                context=context,
                parameters=parameters
            )
            logger.info(f"[AGENT_TASK] MCP handler execution completed. Result success: {result.get('success')}")
            
            # Generate response if successful
            if result.get("success"):
                logger.info(f"[AGENT_TASK] Generating response using LLM client")
                response = await llm_client.generate_response(
                    prompt=task,
                    context=context,
                    temperature=0.6
                )
                logger.info(f"[AGENT_TASK] LLM response generated. Length: {len(response) if response else 0}")
                result["response"] = response
            else:
                logger.warning(f"[AGENT_TASK] MCP handler returned failure: {result.get('error')}")
            
            # Save query for future reference
            if result.get("success"):
                logger.info(f"[AGENT_TASK] Saving query to database")
                query = AcademicQuery(
                    user_id=user_id,
                    query_text=task,
                    agent_type=agent_type,
                    response_text=result.get("response", ""),
                    context=context
                )
                db.add(query)
                db.commit()
                logger.info(f"[AGENT_TASK] Query saved successfully")
            
            logger.info(f"[AGENT_TASK] Returning result. Success: {result.get('success')}")
            return result
            
        except Exception as e:
            logger.error(f"[AGENT_TASK] ERROR executing agent task: {type(e).__name__}: {str(e)}", exc_info=True)
            return {
                "success": False,
                "error": str(e)
            }
    
    @staticmethod
    def get_available_agents() -> list:
        """Get list of available agents."""
        return mcp_handler.get_available_agents()
    
    @staticmethod
    def get_agent_capabilities(agent_type: str) -> list:
        """Get capabilities of specific agent."""
        return mcp_handler.get_agent_capabilities(agent_type)
