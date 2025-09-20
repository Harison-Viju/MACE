"""
Chat API routes for MACE
"""

import logging
from typing import Dict, Any, Optional
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel

from utils.logger import get_logger

logger = get_logger(__name__)

router = APIRouter()


class ChatMessage(BaseModel):
    """Chat message model"""
    message: str
    customer_id: str
    session_id: Optional[str] = None
    context: Optional[Dict[str, Any]] = None


class ChatResponse(BaseModel):
    """Chat response model"""
    response: str
    task_id: str
    intent: str
    agent_used: str
    timestamp: str
    confidence: Optional[float] = None


# Global reference to orchestrator agent (will be injected)
orchestrator_agent = None


def set_orchestrator_agent(agent):
    """Set the orchestrator agent reference"""
    global orchestrator_agent
    orchestrator_agent = agent


@router.post("/", response_model=ChatResponse)
async def send_message(message: ChatMessage):
    """
    Send a message to the MACE system
    
    This endpoint processes customer messages through the multi-agent system
    and returns an intelligent response.
    """
    try:
        if not orchestrator_agent:
            raise HTTPException(status_code=503, detail="Orchestrator agent not available")
        
        logger.info(f"Processing chat message from customer {message.customer_id}")
        
        # Process message through orchestrator
        result = await orchestrator_agent.process_message(
            message=message.message,
            customer_id=message.customer_id,
            session_id=message.session_id or "default"
        )
        
        # Create response
        response = ChatResponse(
            response=result.get("response", "I apologize, but I couldn't process your request."),
            task_id=result.get("task_id", "unknown"),
            intent=result.get("intent", "unknown"),
            agent_used=result.get("agent_used", "unknown"),
            timestamp=result.get("timestamp", ""),
            confidence=result.get("confidence", 0.8)
        )
        
        logger.info(f"Chat response generated for customer {message.customer_id}")
        return response
        
    except Exception as e:
        logger.error(f"Error processing chat message: {e}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


@router.get("/history/{customer_id}")
async def get_chat_history(customer_id: str, limit: int = 50):
    """
    Get chat history for a customer
    
    Returns the conversation history for the specified customer.
    """
    try:
        if not orchestrator_agent:
            raise HTTPException(status_code=503, detail="Orchestrator agent not available")
        
        # Get conversation context
        context = orchestrator_agent.conversation_context.get(customer_id, {})
        
        # Extract chat history
        chat_history = []
        for session_id, session_data in context.get("sessions", {}).items():
            for msg in session_data.get("messages", []):
                chat_history.append({
                    "session_id": session_id,
                    "message": msg["message"],
                    "timestamp": msg["timestamp"],
                    "sender": msg["sender"]
                })
        
        # Sort by timestamp and limit results
        chat_history.sort(key=lambda x: x["timestamp"], reverse=True)
        chat_history = chat_history[:limit]
        
        return {
            "customer_id": customer_id,
            "chat_history": chat_history,
            "total_messages": len(chat_history)
        }
        
    except Exception as e:
        logger.error(f"Error getting chat history: {e}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


@router.get("/context/{customer_id}")
async def get_customer_context(customer_id: str):
    """
    Get customer context and profile
    
    Returns the current context and profile information for a customer.
    """
    try:
        if not orchestrator_agent:
            raise HTTPException(status_code=503, detail="Orchestrator agent not available")
        
        context = orchestrator_agent.conversation_context.get(customer_id, {})
        
        return {
            "customer_id": customer_id,
            "context": context,
            "active_sessions": len(context.get("sessions", {})),
            "customer_profile": context.get("customer_profile", {})
        }
        
    except Exception as e:
        logger.error(f"Error getting customer context: {e}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


@router.post("/feedback")
async def submit_feedback(feedback_data: Dict[str, Any]):
    """
    Submit feedback for a conversation
    
    Allows customers to provide feedback on agent responses.
    """
    try:
        task_id = feedback_data.get("task_id")
        rating = feedback_data.get("rating")  # 1-5 scale
        comment = feedback_data.get("comment", "")
        customer_id = feedback_data.get("customer_id")
        
        if not all([task_id, rating, customer_id]):
            raise HTTPException(status_code=400, detail="Missing required fields")
        
        logger.info(f"Received feedback for task {task_id}: {rating}/5")
        
        # Store feedback (in a real implementation, this would go to a database)
        feedback_record = {
            "task_id": task_id,
            "customer_id": customer_id,
            "rating": rating,
            "comment": comment,
            "timestamp": "2024-01-01T00:00:00Z"  # Would use actual timestamp
        }
        
        return {
            "message": "Feedback submitted successfully",
            "feedback_id": f"FB-{hash(task_id)}",
            "feedback": feedback_record
        }
        
    except Exception as e:
        logger.error(f"Error submitting feedback: {e}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


@router.get("/analytics/summary")
async def get_chat_analytics():
    """
    Get chat analytics summary
    
    Returns summary statistics about chat interactions.
    """
    try:
        if not orchestrator_agent:
            raise HTTPException(status_code=503, detail="Orchestrator agent not available")
        
        # Calculate analytics
        total_customers = len(orchestrator_agent.conversation_context)
        total_tasks = len(orchestrator_agent.task_history)
        
        # Count intents
        intent_counts = {}
        for task in orchestrator_agent.task_history:
            intent = task.get("intent", "unknown")
            intent_counts[intent] = intent_counts.get(intent, 0) + 1
        
        # Count agent usage
        agent_counts = {}
        for task in orchestrator_agent.task_history:
            agent = task.get("agent_used", "unknown")
            agent_counts[agent] = agent_counts.get(agent, 0) + 1
        
        return {
            "total_customers": total_customers,
            "total_tasks": total_tasks,
            "intent_distribution": intent_counts,
            "agent_usage": agent_counts,
            "average_response_time": "2.3s",  # Mock data
            "customer_satisfaction": 4.2  # Mock data
        }
        
    except Exception as e:
        logger.error(f"Error getting chat analytics: {e}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")
