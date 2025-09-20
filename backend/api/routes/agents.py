"""
Agents API routes for MACE
"""

import logging
from typing import Dict, Any, List, Optional
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from utils.logger import get_logger

logger = get_logger(__name__)

router = APIRouter()


class AgentStatus(BaseModel):
    """Agent status model"""
    agent_id: str
    agent_type: str
    status: str
    capabilities: List[str]
    last_heartbeat: str
    current_task: Optional[str] = None
    tasks_completed: int = 0


class AgentCapability(BaseModel):
    """Agent capability model"""
    name: str
    description: str
    parameters: Dict[str, Any]


# Global references (will be injected)
orchestrator_agent = None
a2a_protocol = None


def set_orchestrator_agent(agent):
    """Set the orchestrator agent reference"""
    global orchestrator_agent
    orchestrator_agent = agent


def set_a2a_protocol(protocol):
    """Set the A2A protocol reference"""
    global a2a_protocol
    a2a_protocol = protocol


@router.get("/", response_model=List[AgentStatus])
async def get_all_agents():
    """
    Get all active agents
    
    Returns a list of all registered agents with their current status.
    """
    try:
        if not a2a_protocol:
            raise HTTPException(status_code=503, detail="A2A protocol not available")
        
        agents_status = await a2a_protocol.get_all_agents_status()
        
        # Convert to response format
        agents = []
        for agent_data in agents_status:
            if agent_data:
                agents.append(AgentStatus(
                    agent_id=agent_data["id"],
                    agent_type=agent_data.get("agent_type", "unknown"),
                    status=agent_data["status"],
                    capabilities=agent_data["capabilities"],
                    last_heartbeat=agent_data["last_heartbeat"],
                    current_task=agent_data.get("current_task"),
                    tasks_completed=agent_data.get("tasks_completed", 0)
                ))
        
        logger.info(f"Retrieved status for {len(agents)} agents")
        return agents
        
    except Exception as e:
        logger.error(f"Error getting agents status: {e}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


@router.get("/{agent_id}", response_model=AgentStatus)
async def get_agent(agent_id: str):
    """
    Get specific agent status
    
    Returns detailed status information for a specific agent.
    """
    try:
        if not a2a_protocol:
            raise HTTPException(status_code=503, detail="A2A protocol not available")
        
        agent_status = await a2a_protocol.get_agent_status(agent_id)
        
        if not agent_status:
            raise HTTPException(status_code=404, detail=f"Agent {agent_id} not found")
        
        return AgentStatus(
            agent_id=agent_status["id"],
            agent_type=agent_status.get("agent_type", "unknown"),
            status=agent_status["status"],
            capabilities=agent_status["capabilities"],
            last_heartbeat=agent_status["last_heartbeat"],
            current_task=agent_status.get("current_task"),
            tasks_completed=agent_status.get("tasks_completed", 0)
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting agent {agent_id}: {e}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


@router.get("/{agent_id}/capabilities", response_model=List[AgentCapability])
async def get_agent_capabilities(agent_id: str):
    """
    Get agent capabilities
    
    Returns detailed capability information for a specific agent.
    """
    try:
        if not a2a_protocol:
            raise HTTPException(status_code=503, detail="A2A protocol not available")
        
        agent_status = await a2a_protocol.get_agent_status(agent_id)
        
        if not agent_status:
            raise HTTPException(status_code=404, detail=f"Agent {agent_id} not found")
        
        # Get detailed capabilities from agent registry
        agent_data = a2a_protocol.agents.get(agent_id)
        if not agent_data:
            raise HTTPException(status_code=404, detail=f"Agent {agent_id} not found in registry")
        
        capabilities = []
        for cap in agent_data["capabilities"]:
            capabilities.append(AgentCapability(
                name=cap.name,
                description=cap.description,
                parameters=cap.parameters
            ))
        
        return capabilities
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting capabilities for agent {agent_id}: {e}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


@router.get("/{agent_id}/tasks")
async def get_agent_tasks(agent_id: str, limit: int = 20):
    """
    Get agent task history
    
    Returns recent task history for a specific agent.
    """
    try:
        if not a2a_protocol:
            raise HTTPException(status_code=503, detail="A2A protocol not available")
        
        agent_status = await a2a_protocol.get_agent_status(agent_id)
        
        if not agent_status:
            raise HTTPException(status_code=404, detail=f"Agent {agent_id} not found")
        
        # Get task history from orchestrator
        if orchestrator_agent:
            agent_tasks = [
                task for task in orchestrator_agent.task_history
                if task.get("agent_id") == agent_id
            ]
            
            # Sort by timestamp and limit
            agent_tasks.sort(key=lambda x: x.get("timestamp", ""), reverse=True)
            agent_tasks = agent_tasks[:limit]
            
            return {
                "agent_id": agent_id,
                "tasks": agent_tasks,
                "total_tasks": len(agent_tasks)
            }
        else:
            return {
                "agent_id": agent_id,
                "tasks": [],
                "total_tasks": 0
            }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting tasks for agent {agent_id}: {e}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


@router.post("/{agent_id}/heartbeat")
async def send_heartbeat(agent_id: str):
    """
    Send heartbeat for an agent
    
    Allows agents to send heartbeat signals to maintain their status.
    """
    try:
        if not a2a_protocol:
            raise HTTPException(status_code=503, detail="A2A protocol not available")
        
        # Check if agent exists
        agent_status = await a2a_protocol.get_agent_status(agent_id)
        
        if not agent_status:
            raise HTTPException(status_code=404, detail=f"Agent {agent_id} not found")
        
        # Send heartbeat message
        from protocols.a2a_protocol import A2AMessage, A2AMessageType
        from datetime import datetime
        import uuid
        
        message = A2AMessage(
            id=str(uuid.uuid4()),
            type=A2AMessageType.HEARTBEAT,
            sender=agent_id,
            recipient=None,
            timestamp=datetime.now(),
            payload={"status": "active"}
        )
        
        success = await a2a_protocol.send_message(message)
        
        if success:
            return {"message": "Heartbeat sent successfully", "agent_id": agent_id}
        else:
            raise HTTPException(status_code=500, detail="Failed to send heartbeat")
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error sending heartbeat for agent {agent_id}: {e}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


@router.get("/active/tasks")
async def get_active_tasks():
    """
    Get all active tasks
    
    Returns a list of currently active tasks across all agents.
    """
    try:
        if not a2a_protocol:
            raise HTTPException(status_code=503, detail="A2A protocol not available")
        
        active_tasks = await a2a_protocol.get_active_tasks()
        
        return {
            "active_tasks": active_tasks,
            "total_active": len(active_tasks)
        }
        
    except Exception as e:
        logger.error(f"Error getting active tasks: {e}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


@router.get("/stats/summary")
async def get_agents_summary():
    """
    Get agents summary statistics
    
    Returns summary statistics about agent performance and status.
    """
    try:
        if not a2a_protocol:
            raise HTTPException(status_code=503, detail="A2A protocol not available")
        
        agents_status = await a2a_protocol.get_all_agents_status()
        active_tasks = await a2a_protocol.get_active_tasks()
        
        # Calculate statistics
        total_agents = len(agents_status)
        active_agents = len([a for a in agents_status if a and a["status"] == "idle"])
        busy_agents = len([a for a in agents_status if a and a["status"] == "busy"])
        offline_agents = len([a for a in agents_status if a and a["status"] == "offline"])
        
        # Count capabilities
        all_capabilities = set()
        for agent in agents_status:
            if agent:
                all_capabilities.update(agent["capabilities"])
        
        return {
            "total_agents": total_agents,
            "active_agents": active_agents,
            "busy_agents": busy_agents,
            "offline_agents": offline_agents,
            "active_tasks": len(active_tasks),
            "total_capabilities": len(all_capabilities),
            "capabilities": list(all_capabilities)
        }
        
    except Exception as e:
        logger.error(f"Error getting agents summary: {e}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")
