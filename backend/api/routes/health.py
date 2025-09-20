"""
Health check API routes for MACE
"""

import logging
from typing import Dict, Any
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from datetime import datetime

from utils.logger import get_logger

logger = get_logger(__name__)

router = APIRouter()


class HealthStatus(BaseModel):
    """Health status model"""
    status: str
    timestamp: str
    version: str
    uptime: str
    components: Dict[str, Any]


class ComponentStatus(BaseModel):
    """Component status model"""
    name: str
    status: str
    message: str
    last_check: str


# Global references (will be injected)
orchestrator_agent = None
a2a_protocol = None
mcp_server = None


def set_orchestrator_agent(agent):
    """Set the orchestrator agent reference"""
    global orchestrator_agent
    orchestrator_agent = agent


def set_a2a_protocol(protocol):
    """Set the A2A protocol reference"""
    global a2a_protocol
    a2a_protocol = protocol


def set_mcp_server(server):
    """Set the MCP server reference"""
    global mcp_server
    mcp_server = server


@router.get("/", response_model=HealthStatus)
async def health_check():
    """
    Basic health check
    
    Returns the overall health status of the MACE system.
    """
    try:
        # Check component statuses
        components = await _check_all_components()
        
        # Determine overall status
        overall_status = "healthy"
        if any(comp["status"] == "unhealthy" for comp in components.values()):
            overall_status = "degraded"
        if any(comp["status"] == "down" for comp in components.values()):
            overall_status = "unhealthy"
        
        # Calculate uptime (mock data)
        uptime = "2h 15m 30s"  # In real implementation, track actual uptime
        
        health_status = HealthStatus(
            status=overall_status,
            timestamp=datetime.now().isoformat(),
            version="1.0.0",
            uptime=uptime,
            components=components
        )
        
        logger.info(f"Health check completed: {overall_status}")
        return health_status
        
    except Exception as e:
        logger.error(f"Error in health check: {e}")
        raise HTTPException(status_code=500, detail=f"Health check failed: {str(e)}")


@router.get("/detailed")
async def detailed_health_check():
    """
    Detailed health check
    
    Returns detailed health information for all system components.
    """
    try:
        components = await _check_all_components()
        
        # Get system metrics
        system_metrics = await _get_system_metrics()
        
        # Get agent statuses
        agent_statuses = []
        if a2a_protocol:
            try:
                agent_statuses = await a2a_protocol.get_all_agents_status()
            except Exception as e:
                logger.warning(f"Could not get agent statuses: {e}")
        
        return {
            "overall_status": "healthy" if all(comp["status"] == "healthy" for comp in components.values()) else "degraded",
            "timestamp": datetime.now().isoformat(),
            "components": components,
            "system_metrics": system_metrics,
            "agents": agent_statuses,
            "recommendations": await _get_health_recommendations(components)
        }
        
    except Exception as e:
        logger.error(f"Error in detailed health check: {e}")
        raise HTTPException(status_code=500, detail=f"Detailed health check failed: {str(e)}")


@router.get("/components/{component_name}")
async def component_health_check(component_name: str):
    """
    Component-specific health check
    
    Returns health status for a specific component.
    """
    try:
        components = await _check_all_components()
        
        if component_name not in components:
            raise HTTPException(status_code=404, detail=f"Component {component_name} not found")
        
        component_status = components[component_name]
        
        return {
            "component": component_name,
            "status": component_status["status"],
            "message": component_status["message"],
            "last_check": component_status["last_check"],
            "details": component_status.get("details", {})
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error checking component {component_name}: {e}")
        raise HTTPException(status_code=500, detail=f"Component health check failed: {str(e)}")


async def _check_all_components() -> Dict[str, Any]:
    """Check health of all system components"""
    components = {}
    
    # Check orchestrator agent
    components["orchestrator"] = await _check_orchestrator()
    
    # Check A2A protocol
    components["a2a_protocol"] = await _check_a2a_protocol()
    
    # Check MCP server
    components["mcp_server"] = await _check_mcp_server()
    
    # Check database (mock)
    components["database"] = await _check_database()
    
    # Check external services (mock)
    components["external_services"] = await _check_external_services()
    
    return components


async def _check_orchestrator() -> Dict[str, Any]:
    """Check orchestrator agent health"""
    try:
        if orchestrator_agent:
            status = orchestrator_agent.get_status()
            return {
                "status": "healthy",
                "message": "Orchestrator agent is running",
                "last_check": datetime.now().isoformat(),
                "details": {
                    "agent_id": status["agent_id"],
                    "active_agents": status["active_agents"],
                    "conversation_contexts": status["conversation_contexts"],
                    "task_history_count": status["task_history_count"]
                }
            }
        else:
            return {
                "status": "down",
                "message": "Orchestrator agent not initialized",
                "last_check": datetime.now().isoformat()
            }
    except Exception as e:
        return {
            "status": "unhealthy",
            "message": f"Orchestrator agent error: {str(e)}",
            "last_check": datetime.now().isoformat()
        }


async def _check_a2a_protocol() -> Dict[str, Any]:
    """Check A2A protocol health"""
    try:
        if a2a_protocol:
            agents_status = await a2a_protocol.get_all_agents_status()
            active_tasks = await a2a_protocol.get_active_tasks()
            
            return {
                "status": "healthy",
                "message": "A2A protocol is running",
                "last_check": datetime.now().isoformat(),
                "details": {
                    "registered_agents": len(agents_status),
                    "active_tasks": len(active_tasks),
                    "protocol_running": a2a_protocol.running
                }
            }
        else:
            return {
                "status": "down",
                "message": "A2A protocol not initialized",
                "last_check": datetime.now().isoformat()
            }
    except Exception as e:
        return {
            "status": "unhealthy",
            "message": f"A2A protocol error: {str(e)}",
            "last_check": datetime.now().isoformat()
        }


async def _check_mcp_server() -> Dict[str, Any]:
    """Check MCP server health"""
    try:
        if mcp_server:
            return {
                "status": "healthy",
                "message": "MCP server is running",
                "last_check": datetime.now().isoformat(),
                "details": {
                    "registered_tools": len(mcp_server.tools),
                    "registered_resources": len(mcp_server.resources),
                    "server_running": mcp_server.running
                }
            }
        else:
            return {
                "status": "down",
                "message": "MCP server not initialized",
                "last_check": datetime.now().isoformat()
            }
    except Exception as e:
        return {
            "status": "unhealthy",
            "message": f"MCP server error: {str(e)}",
            "last_check": datetime.now().isoformat()
        }


async def _check_database() -> Dict[str, Any]:
    """Check database health (mock)"""
    try:
        # Mock database check
        return {
            "status": "healthy",
            "message": "Database connection is healthy",
            "last_check": datetime.now().isoformat(),
            "details": {
                "connection_pool": "active",
                "query_performance": "normal",
                "storage_usage": "45%"
            }
        }
    except Exception as e:
        return {
            "status": "unhealthy",
            "message": f"Database error: {str(e)}",
            "last_check": datetime.now().isoformat()
        }


async def _check_external_services() -> Dict[str, Any]:
    """Check external services health (mock)"""
    try:
        # Mock external services check
        return {
            "status": "healthy",
            "message": "External services are accessible",
            "last_check": datetime.now().isoformat(),
            "details": {
                "openai_api": "accessible",
                "huggingface_api": "accessible",
                "response_times": "normal"
            }
        }
    except Exception as e:
        return {
            "status": "unhealthy",
            "message": f"External services error: {str(e)}",
            "last_check": datetime.now().isoformat()
        }


async def _get_system_metrics() -> Dict[str, Any]:
    """Get system metrics"""
    return {
        "cpu_usage": 45.2,
        "memory_usage": 67.8,
        "disk_usage": 23.1,
        "network_io": "normal",
        "active_connections": 15
    }


async def _get_health_recommendations(components: Dict[str, Any]) -> list:
    """Get health recommendations based on component status"""
    recommendations = []
    
    for component_name, component_status in components.items():
        if component_status["status"] == "unhealthy":
            recommendations.append(f"Investigate {component_name}: {component_status['message']}")
        elif component_status["status"] == "degraded":
            recommendations.append(f"Monitor {component_name}: Performance may be affected")
    
    if not recommendations:
        recommendations.append("All systems are operating normally")
    
    return recommendations
