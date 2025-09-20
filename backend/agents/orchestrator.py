"""
Lead Orchestrator Agent - Manages task delegation and coordinates responses
"""

import asyncio
import json
import logging
from typing import Dict, Any, List, Optional
from datetime import datetime
import uuid

from protocols.mcp_server import MCPServer
from protocols.a2a_protocol import A2AProtocol, A2AMessage, A2AMessageType, Task, TaskPriority, AgentCapability
from utils.logger import get_logger

logger = get_logger(__name__)


class LeadOrchestratorAgent:
    """Lead Orchestrator Agent that manages task delegation and coordinates responses"""
    
    def __init__(self, mcp_server: MCPServer, a2a_protocol: A2AProtocol):
        self.agent_id = "orchestrator"
        self.mcp_server = mcp_server
        self.a2a_protocol = a2a_protocol
        self.active_agents: Dict[str, Dict[str, Any]] = {}
        self.conversation_context: Dict[str, Any] = {}
        self.task_history: List[Dict[str, Any]] = []
        self.running = False
        
        # Agent capabilities
        self.capabilities = [
            AgentCapability(
                name="task_delegation",
                description="Delegate tasks to specialized agents",
                parameters={"task_type": "string", "priority": "string"},
                handler=self._delegate_task
            ),
            AgentCapability(
                name="response_coordination",
                description="Coordinate responses from multiple agents",
                parameters={"responses": "array"},
                handler=self._coordinate_responses
            ),
            AgentCapability(
                name="intent_classification",
                description="Classify customer intent and route appropriately",
                parameters={"message": "string"},
                handler=self._classify_intent
            )
        ]
    
    async def initialize(self):
        """Initialize the orchestrator agent"""
        logger.info("Initializing Lead Orchestrator Agent...")
        
        # Register with A2A protocol
        await self.a2a_protocol.register_agent(self.agent_id, self.capabilities)
        
        # Register message handlers
        self.a2a_protocol.register_message_handler(
            A2AMessageType.TASK_RESPONSE, 
            self._handle_task_response
        )
        self.a2a_protocol.register_message_handler(
            A2AMessageType.STATUS_UPDATE, 
            self._handle_status_update
        )
        
        self.running = True
        logger.info("Lead Orchestrator Agent initialized successfully")
    
    async def shutdown(self):
        """Shutdown the orchestrator agent"""
        logger.info("Shutting down Lead Orchestrator Agent...")
        self.running = False
        await self.a2a_protocol.unregister_agent(self.agent_id)
        logger.info("Lead Orchestrator Agent shutdown complete")
    
    async def process_message(self, message: str, customer_id: str, session_id: str) -> Dict[str, Any]:
        """Process incoming customer message"""
        try:
            logger.info(f"Processing message from customer {customer_id}")
            
            # Update conversation context
            await self._update_conversation_context(customer_id, message, session_id)
            
            # Classify intent
            intent = await self._classify_intent(message)
            
            # Determine required capabilities
            required_capabilities = await self._determine_required_capabilities(intent, message)
            
            # Create task
            task = Task(
                id=str(uuid.uuid4()),
                title=f"Handle {intent} request",
                description=message,
                priority=self._determine_priority(intent, message),
                required_capabilities=required_capabilities,
                context={
                    "customer_id": customer_id,
                    "session_id": session_id,
                    "intent": intent,
                    "message": message
                },
                created_by=self.agent_id
            )
            
            # Delegate task
            task_id = await self.a2a_protocol.create_task(task)
            
            # Wait for response (with timeout)
            response = await self._wait_for_task_response(task_id, timeout=30)
            
            if response:
                # Coordinate final response
                final_response = await self._coordinate_responses([response])
                
                # Update task history
                self.task_history.append({
                    "task_id": task_id,
                    "customer_id": customer_id,
                    "intent": intent,
                    "response": final_response,
                    "timestamp": datetime.now().isoformat()
                })
                
                return {
                    "response": final_response,
                    "task_id": task_id,
                    "intent": intent,
                    "agent_used": response.get("agent_id", "unknown")
                }
            else:
                # Fallback response
                return {
                    "response": "I apologize, but I'm having trouble processing your request right now. Please try again or contact our support team.",
                    "task_id": task_id,
                    "intent": intent,
                    "agent_used": "fallback"
                }
                
        except Exception as e:
            logger.error(f"Error processing message: {e}")
            return {
                "response": "I apologize for the technical difficulty. Please try again.",
                "error": str(e)
            }
    
    async def process_websocket_message(self, message: str, client_id: str) -> str:
        """Process WebSocket message"""
        try:
            data = json.loads(message)
            message_type = data.get("type")
            
            if message_type == "chat":
                customer_id = data.get("customer_id", client_id)
                session_id = data.get("session_id", str(uuid.uuid4()))
                text = data.get("message", "")
                
                result = await self.process_message(text, customer_id, session_id)
                return json.dumps(result)
            
            elif message_type == "status":
                agents_status = await self.a2a_protocol.get_all_agents_status()
                return json.dumps({
                    "type": "status",
                    "agents": agents_status,
                    "active_tasks": len(self.a2a_protocol.active_tasks)
                })
            
            else:
                return json.dumps({"error": "Unknown message type"})
                
        except Exception as e:
            logger.error(f"Error processing WebSocket message: {e}")
            return json.dumps({"error": str(e)})
    
    async def _classify_intent(self, message: str) -> str:
        """Classify customer intent"""
        # Simple intent classification based on keywords
        message_lower = message.lower()
        
        if any(word in message_lower for word in ["password", "login", "account", "sign in"]):
            return "account_help"
        elif any(word in message_lower for word in ["bill", "payment", "charge", "invoice", "refund"]):
            return "billing"
        elif any(word in message_lower for word in ["bug", "error", "not working", "broken", "issue"]):
            return "technical_support"
        elif any(word in message_lower for word in ["feature", "how to", "tutorial", "guide"]):
            return "product_info"
        elif any(word in message_lower for word in ["cancel", "delete", "remove", "close"]):
            return "account_management"
        else:
            return "general_inquiry"
    
    async def _determine_required_capabilities(self, intent: str, message: str) -> List[str]:
        """Determine required capabilities based on intent"""
        capability_mapping = {
            "account_help": ["account_support", "password_reset"],
            "billing": ["billing_support", "payment_processing"],
            "technical_support": ["technical_support", "bug_reporting"],
            "product_info": ["product_knowledge", "documentation"],
            "account_management": ["account_support", "data_management"],
            "general_inquiry": ["general_support", "information_retrieval"]
        }
        
        return capability_mapping.get(intent, ["general_support"])
    
    def _determine_priority(self, intent: str, message: str) -> TaskPriority:
        """Determine task priority"""
        urgent_keywords = ["urgent", "emergency", "critical", "asap"]
        high_keywords = ["important", "priority", "soon"]
        
        message_lower = message.lower()
        
        if any(word in message_lower for word in urgent_keywords):
            return TaskPriority.URGENT
        elif any(word in message_lower for word in high_keywords):
            return TaskPriority.HIGH
        else:
            return TaskPriority.MEDIUM
    
    async def _update_conversation_context(self, customer_id: str, message: str, session_id: str):
        """Update conversation context"""
        if customer_id not in self.conversation_context:
            self.conversation_context[customer_id] = {
                "sessions": {},
                "customer_profile": await self._get_customer_profile(customer_id)
            }
        
        if session_id not in self.conversation_context[customer_id]["sessions"]:
            self.conversation_context[customer_id]["sessions"][session_id] = {
                "messages": [],
                "start_time": datetime.now().isoformat()
            }
        
        self.conversation_context[customer_id]["sessions"][session_id]["messages"].append({
            "message": message,
            "timestamp": datetime.now().isoformat(),
            "sender": "customer"
        })
    
    async def _get_customer_profile(self, customer_id: str) -> Dict[str, Any]:
        """Get customer profile using MCP tools"""
        try:
            # Use MCP tool to get customer profile
            result = await self.mcp_server._get_customer_profile(customer_id)
            return json.loads(result)
        except Exception as e:
            logger.error(f"Error getting customer profile: {e}")
            return {"customer_id": customer_id, "error": str(e)}
    
    async def _wait_for_task_response(self, task_id: str, timeout: int = 30) -> Optional[Dict[str, Any]]:
        """Wait for task response with timeout"""
        start_time = datetime.now()
        
        while (datetime.now() - start_time).total_seconds() < timeout:
            # Check if task is completed
            if task_id not in self.a2a_protocol.active_tasks:
                # Task completed, find response in task history
                for task_record in self.task_history:
                    if task_record.get("task_id") == task_id:
                        return task_record.get("response")
            
            await asyncio.sleep(0.5)
        
        logger.warning(f"Task {task_id} response timeout")
        return None
    
    async def _coordinate_responses(self, responses: List[Dict[str, Any]]) -> str:
        """Coordinate responses from multiple agents"""
        if not responses:
            return "I apologize, but I couldn't process your request at this time."
        
        # For now, return the first response
        # In a more sophisticated implementation, this would combine and synthesize responses
        response = responses[0]
        
        if isinstance(response, dict):
            return response.get("content", "Response received")
        else:
            return str(response)
    
    async def _handle_task_response(self, message: A2AMessage):
        """Handle task response from other agents"""
        try:
            task_id = message.payload.get("task_id")
            response_content = message.payload.get("response")
            agent_id = message.sender
            
            logger.info(f"Received task response from {agent_id} for task {task_id}")
            
            # Store response in task history
            self.task_history.append({
                "task_id": task_id,
                "agent_id": agent_id,
                "response": response_content,
                "timestamp": datetime.now().isoformat()
            })
            
        except Exception as e:
            logger.error(f"Error handling task response: {e}")
    
    async def _handle_status_update(self, message: A2AMessage):
        """Handle status update from other agents"""
        try:
            agent_id = message.payload.get("agent_id")
            status = message.payload.get("status")
            
            self.active_agents[agent_id] = {
                "status": status,
                "last_update": datetime.now().isoformat()
            }
            
            logger.info(f"Agent {agent_id} status updated to {status}")
            
        except Exception as e:
            logger.error(f"Error handling status update: {e}")
    
    async def _delegate_task(self, task_type: str, priority: str, **kwargs) -> str:
        """Delegate task to appropriate agent"""
        # This is a placeholder for the actual delegation logic
        return f"Task delegated: {task_type} with priority {priority}"
    
    def get_status(self) -> Dict[str, Any]:
        """Get orchestrator status"""
        return {
            "agent_id": self.agent_id,
            "status": "running" if self.running else "stopped",
            "active_agents": len(self.active_agents),
            "conversation_contexts": len(self.conversation_context),
            "task_history_count": len(self.task_history),
            "capabilities": [cap.name for cap in self.capabilities]
        }
