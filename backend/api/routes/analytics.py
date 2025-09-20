"""
Analytics API routes for MACE
"""

import logging
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel

from utils.logger import get_logger

logger = get_logger(__name__)

router = APIRouter()


class AnalyticsMetrics(BaseModel):
    """Analytics metrics model"""
    metric_name: str
    value: float
    unit: str
    timestamp: str
    metadata: Optional[Dict[str, Any]] = None


class PerformanceReport(BaseModel):
    """Performance report model"""
    period: str
    total_requests: int
    average_response_time: float
    success_rate: float
    agent_utilization: Dict[str, float]
    intent_distribution: Dict[str, int]
    customer_satisfaction: float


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


@router.get("/metrics", response_model=List[AnalyticsMetrics])
async def get_metrics(
    metric_type: Optional[str] = Query(None, description="Filter by metric type"),
    hours: int = Query(24, description="Hours of data to retrieve")
):
    """
    Get analytics metrics
    
    Returns various performance and usage metrics for the MACE system.
    """
    try:
        if not orchestrator_agent or not a2a_protocol:
            raise HTTPException(status_code=503, detail="System components not available")
        
        metrics = []
        
        # System metrics
        if not metric_type or metric_type == "system":
            metrics.extend([
                AnalyticsMetrics(
                    metric_name="total_customers",
                    value=len(orchestrator_agent.conversation_context),
                    unit="count",
                    timestamp=datetime.now().isoformat()
                ),
                AnalyticsMetrics(
                    metric_name="total_tasks",
                    value=len(orchestrator_agent.task_history),
                    unit="count",
                    timestamp=datetime.now().isoformat()
                ),
                AnalyticsMetrics(
                    metric_name="active_agents",
                    value=len(a2a_protocol.agents),
                    unit="count",
                    timestamp=datetime.now().isoformat()
                )
            ])
        
        # Performance metrics
        if not metric_type or metric_type == "performance":
            # Mock performance data
            metrics.extend([
                AnalyticsMetrics(
                    metric_name="average_response_time",
                    value=2.3,
                    unit="seconds",
                    timestamp=datetime.now().isoformat()
                ),
                AnalyticsMetrics(
                    metric_name="success_rate",
                    value=94.5,
                    unit="percentage",
                    timestamp=datetime.now().isoformat()
                ),
                AnalyticsMetrics(
                    metric_name="throughput",
                    value=150.2,
                    unit="requests_per_minute",
                    timestamp=datetime.now().isoformat()
                )
            ])
        
        # Agent metrics
        if not metric_type or metric_type == "agents":
            agents_status = await a2a_protocol.get_all_agents_status()
            busy_agents = len([a for a in agents_status if a and a["status"] == "busy"])
            
            metrics.extend([
                AnalyticsMetrics(
                    metric_name="agent_utilization",
                    value=(busy_agents / len(agents_status)) * 100 if agents_status else 0,
                    unit="percentage",
                    timestamp=datetime.now().isoformat()
                ),
                AnalyticsMetrics(
                    metric_name="idle_agents",
                    value=len([a for a in agents_status if a and a["status"] == "idle"]),
                    unit="count",
                    timestamp=datetime.now().isoformat()
                )
            ])
        
        logger.info(f"Retrieved {len(metrics)} metrics")
        return metrics
        
    except Exception as e:
        logger.error(f"Error getting metrics: {e}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


@router.get("/performance", response_model=PerformanceReport)
async def get_performance_report(
    period: str = Query("24h", description="Time period: 1h, 24h, 7d, 30d")
):
    """
    Get performance report
    
    Returns a comprehensive performance report for the specified time period.
    """
    try:
        if not orchestrator_agent or not a2a_protocol:
            raise HTTPException(status_code=503, detail="System components not available")
        
        # Calculate performance metrics
        total_requests = len(orchestrator_agent.task_history)
        
        # Intent distribution
        intent_distribution = {}
        for task in orchestrator_agent.task_history:
            intent = task.get("intent", "unknown")
            intent_distribution[intent] = intent_distribution.get(intent, 0) + 1
        
        # Agent utilization
        agents_status = await a2a_protocol.get_all_agents_status()
        agent_utilization = {}
        for agent in agents_status:
            if agent:
                agent_utilization[agent["id"]] = 75.0 if agent["status"] == "busy" else 25.0
        
        # Mock additional metrics
        average_response_time = 2.3
        success_rate = 94.5
        customer_satisfaction = 4.2
        
        report = PerformanceReport(
            period=period,
            total_requests=total_requests,
            average_response_time=average_response_time,
            success_rate=success_rate,
            agent_utilization=agent_utilization,
            intent_distribution=intent_distribution,
            customer_satisfaction=customer_satisfaction
        )
        
        logger.info(f"Generated performance report for period: {period}")
        return report
        
    except Exception as e:
        logger.error(f"Error generating performance report: {e}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


@router.get("/intents")
async def get_intent_analytics():
    """
    Get intent analytics
    
    Returns analytics about customer intents and their distribution.
    """
    try:
        if not orchestrator_agent:
            raise HTTPException(status_code=503, detail="Orchestrator agent not available")
        
        # Analyze intents from task history
        intent_counts = {}
        intent_responses = {}
        
        for task in orchestrator_agent.task_history:
            intent = task.get("intent", "unknown")
            intent_counts[intent] = intent_counts.get(intent, 0) + 1
            
            if intent not in intent_responses:
                intent_responses[intent] = []
            intent_responses[intent].append(task.get("response", ""))
        
        # Calculate intent statistics
        total_intents = sum(intent_counts.values())
        intent_percentages = {
            intent: (count / total_intents) * 100
            for intent, count in intent_counts.items()
        }
        
        return {
            "intent_distribution": intent_counts,
            "intent_percentages": intent_percentages,
            "total_intents": total_intents,
            "unique_intents": len(intent_counts),
            "top_intents": sorted(intent_counts.items(), key=lambda x: x[1], reverse=True)[:5]
        }
        
    except Exception as e:
        logger.error(f"Error getting intent analytics: {e}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


@router.get("/agents/performance")
async def get_agent_performance():
    """
    Get agent performance analytics
    
    Returns performance metrics for individual agents.
    """
    try:
        if not orchestrator_agent or not a2a_protocol:
            raise HTTPException(status_code=503, detail="System components not available")
        
        agents_status = await a2a_protocol.get_all_agents_status()
        agent_performance = {}
        
        for agent in agents_status:
            if agent:
                agent_id = agent["id"]
                
                # Count tasks handled by this agent
                agent_tasks = [
                    task for task in orchestrator_agent.task_history
                    if task.get("agent_id") == agent_id
                ]
                
                # Calculate performance metrics
                total_tasks = len(agent_tasks)
                avg_response_time = 2.1  # Mock data
                success_rate = 96.0  # Mock data
                
                agent_performance[agent_id] = {
                    "agent_id": agent_id,
                    "status": agent["status"],
                    "total_tasks": total_tasks,
                    "average_response_time": avg_response_time,
                    "success_rate": success_rate,
                    "capabilities": agent["capabilities"],
                    "last_heartbeat": agent["last_heartbeat"]
                }
        
        return {
            "agent_performance": agent_performance,
            "summary": {
                "total_agents": len(agent_performance),
                "active_agents": len([a for a in agent_performance.values() if a["status"] == "idle"]),
                "average_tasks_per_agent": sum(a["total_tasks"] for a in agent_performance.values()) / len(agent_performance) if agent_performance else 0
            }
        }
        
    except Exception as e:
        logger.error(f"Error getting agent performance: {e}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


@router.get("/trends")
async def get_trends(
    metric: str = Query("requests", description="Metric to analyze: requests, response_time, satisfaction"),
    days: int = Query(7, description="Number of days to analyze")
):
    """
    Get trend analytics
    
    Returns trend data for specified metrics over time.
    """
    try:
        if not orchestrator_agent:
            raise HTTPException(status_code=503, detail="Orchestrator agent not available")
        
        # Generate mock trend data
        trends = []
        base_date = datetime.now() - timedelta(days=days)
        
        for i in range(days):
            date = base_date + timedelta(days=i)
            
            if metric == "requests":
                # Mock request trend
                value = 100 + (i * 5) + (hash(str(date)) % 20)
            elif metric == "response_time":
                # Mock response time trend
                value = 2.0 + (i * 0.1) + (hash(str(date)) % 10) * 0.05
            elif metric == "satisfaction":
                # Mock satisfaction trend
                value = 4.0 + (i * 0.05) + (hash(str(date)) % 10) * 0.1
            else:
                value = 0
            
            trends.append({
                "date": date.isoformat(),
                "value": value,
                "metric": metric
            })
        
        return {
            "metric": metric,
            "period_days": days,
            "trends": trends,
            "summary": {
                "min_value": min(t["value"] for t in trends),
                "max_value": max(t["value"] for t in trends),
                "avg_value": sum(t["value"] for t in trends) / len(trends),
                "trend_direction": "increasing" if trends[-1]["value"] > trends[0]["value"] else "decreasing"
            }
        }
        
    except Exception as e:
        logger.error(f"Error getting trends: {e}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


@router.get("/dashboard")
async def get_dashboard_data():
    """
    Get dashboard data
    
    Returns comprehensive data for the analytics dashboard.
    """
    try:
        if not orchestrator_agent or not a2a_protocol:
            raise HTTPException(status_code=503, detail="System components not available")
        
        # Get all analytics data
        metrics = await get_metrics()
        performance = await get_performance_report("24h")
        intents = await get_intent_analytics()
        agent_performance = await get_agent_performance()
        
        return {
            "metrics": [m.dict() for m in metrics],
            "performance": performance.dict(),
            "intents": intents,
            "agent_performance": agent_performance,
            "last_updated": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error getting dashboard data: {e}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")
