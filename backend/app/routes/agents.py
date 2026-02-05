"""
MCP Agent Routes
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.utils.database import get_db
from app.models.schemas import MCPAgentTaskRequest, MCPAgentTaskResponse
from app.services import MCPAgentService
import logging

router = APIRouter(prefix="/api/v1/agents", tags=["agents"])
logger = logging.getLogger(__name__)


@router.get("/", tags=["Agents"])
async def list_available_agents():
    """
    Get list of available MCP agents.
    
    Returns information about all available academic agents and their capabilities.
    """
    logger.info(f"[AGENTS_ROUTE] GET / called - listing available agents")
    agents = MCPAgentService.get_available_agents()
    logger.info(f"[AGENTS_ROUTE] Found {len(agents)} available agents")
    return {
        "total_agents": len(agents),
        "agents": agents
    }


@router.get("/{agent_type}", tags=["Agents"])
async def get_agent_info(agent_type: str):
    """Get detailed information about a specific agent."""
    logger.info(f"[AGENTS_ROUTE] GET /{agent_type} called - retrieving agent info")
    from app.utils.mcp_handler import mcp_handler
    
    agent = mcp_handler.get_agent(agent_type)
    if not agent:
        logger.warning(f"[AGENTS_ROUTE] Agent '{agent_type}' not found")
        raise HTTPException(status_code=404, detail=f"Agent '{agent_type}' not found")
    
    logger.info(f"[AGENTS_ROUTE] Agent found: {agent_type}, retrieving capabilities")
    capabilities = MCPAgentService.get_agent_capabilities(agent_type)
    logger.info(f"[AGENTS_ROUTE] Agent capabilities retrieved, returning response")
    
    return {
        "agent_type": agent_type,
        **agent,
        "capabilities": capabilities
    }


@router.post("/execute-task", response_model=MCPAgentTaskResponse)
async def execute_agent_task(
    request: MCPAgentTaskRequest,
    user_id: int,
    db: Session = Depends(get_db)
):
    """
    Execute a task using a specific MCP agent.
    
    - **agent_type**: Type of agent (research_assistant, academic_advisor, query_resolver, document_analyzer, assessment_helper)
    - **task**: Description of the task to execute
    - **context**: Optional context to help the agent
    - **parameters**: Optional additional parameters for the task
    """
    logger.info(f"[AGENTS_ROUTE] POST /execute-task called: agent_type={request.agent_type}, user_id={user_id}")
    logger.info(f"[AGENTS_ROUTE] Task: {request.task[:50]}...")
    try:
        logger.info(f"[AGENTS_ROUTE] Calling MCPAgentService.execute_agent_task()")
        result = await MCPAgentService.execute_agent_task(
            db=db,
            user_id=user_id,
            agent_type=request.agent_type,
            task=request.task,
            context=request.context,
            parameters=request.parameters
        )
        
        logger.info(f"[AGENTS_ROUTE] Task execution completed. Success: {result.get('success')}")
        return MCPAgentTaskResponse(
            success=result.get("success", False),
            agent_type=request.agent_type,
            agent_name=result.get("agent_name", "Unknown"),
            task=request.task,
            result=result.get("response"),
            error=result.get("error")
        )
    except Exception as e:
        logger.error(f"[AGENTS_ROUTE] ERROR executing agent task: {type(e).__name__}: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{agent_type}/capabilities", tags=["Agents"])
async def get_agent_capabilities(agent_type: str):
    """Get capabilities of a specific agent."""
    logger.info(f"[AGENTS_ROUTE] GET /{agent_type}/capabilities called")
    capabilities = MCPAgentService.get_agent_capabilities(agent_type)
    if not capabilities:
        logger.warning(f"[AGENTS_ROUTE] Agent '{agent_type}' not found")
        raise HTTPException(status_code=404, detail=f"Agent '{agent_type}' not found")
    
    logger.info(f"[AGENTS_ROUTE] Returning capabilities for agent {agent_type}")
    return {
        "agent_type": agent_type,
        "capabilities": capabilities
    }
