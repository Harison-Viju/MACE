"""
A2A (Agent-to-Agent) Protocol Implementation
Enables communication between different AI agents
"""

import asyncio
import json
import logging
import uuid
from typing import Dict, Any, List, Optional, Callable
from dataclasses import dataclass, asdict
from enum import Enum
from datetime import datetime

logger = logging.getLogger(__name__)


class A2AMessageType(Enum):
    """A2A message types"""
    TASK_REQUEST = "task_request"
    TASK_RESPONSE = "task_response"
    TASK_DELEGATION = "task_delegation"
    STATUS_UPDATE = "status_update"
    HEARTBEAT = "heartbeat"
    ERROR = "error"


class TaskPriority(Enum):
    """Task priority levels"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    URGENT = "urgent"


class AgentStatus(Enum):
    """Agent status"""
    IDLE = "idle"
    BUSY = "busy"
    OFFLINE = "offline"
    ERROR = "error"


@dataclass
class A2AMessage:
    """A2A message structure"""
    id: str
    type: A2AMessageType
    sender: str
    recipient: Optional[str]
    timestamp: datetime
    payload: Dict[str, Any]
    correlation_id: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        data = asdict(self)
        data['type'] = self.type.value
        data['timestamp'] = self.timestamp.isoformat()
        return data
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'A2AMessage':
        """Create from dictionary"""
        data['type'] = A2AMessageType(data['type'])
        data['timestamp'] = datetime.fromisoformat(data['timestamp'])
        return cls(**data)


@dataclass
class Task:
    """Task definition"""
    id: str
    title: str
    description: str
    priority: TaskPriority
    required_capabilities: List[str]
    context: Dict[str, Any]
    deadline: Optional[datetime] = None
    created_by: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        data = asdict(self)
        data['priority'] = self.priority.value
        if self.deadline:
            data['deadline'] = self.deadline.isoformat()
        return data


@dataclass
class AgentCapability:
    """Agent capability definition"""
    name: str
    description: str
    parameters: Dict[str, Any]
    handler: Callable


class A2AProtocol:
    """A2A Protocol implementation for agent-to-agent communication"""
    
    def __init__(self):
        self.agents: Dict[str, Dict[str, Any]] = {}
        self.message_queue: asyncio.Queue = asyncio.Queue()
        self.running = False
        self.message_handlers: Dict[A2AMessageType, List[Callable]] = {}
        self.task_queue: asyncio.Queue = asyncio.Queue()
        self.active_tasks: Dict[str, Task] = {}
        
    async def start(self):
        """Start the A2A protocol"""
        logger.info("Starting A2A Protocol...")
        
        # Initialize message handlers
        self._register_default_handlers()
        
        # Start message processing loop
        self.running = True
        asyncio.create_task(self._message_processor())
        asyncio.create_task(self._task_processor())
        asyncio.create_task(self._heartbeat_monitor())
        
        logger.info("A2A Protocol started successfully")
    
    async def stop(self):
        """Stop the A2A protocol"""
        logger.info("Stopping A2A Protocol...")
        self.running = False
        logger.info("A2A Protocol stopped")
    
    async def register_agent(self, agent_id: str, capabilities: List[AgentCapability], status: AgentStatus = AgentStatus.IDLE):
        """Register a new agent"""
        self.agents[agent_id] = {
            "id": agent_id,
            "capabilities": capabilities,
            "status": status,
            "last_heartbeat": datetime.now(),
            "message_queue": asyncio.Queue()
        }
        logger.info(f"Registered agent: {agent_id}")
        
        # Notify other agents
        await self.broadcast_message(
            A2AMessage(
                id=str(uuid.uuid4()),
                type=A2AMessageType.STATUS_UPDATE,
                sender="system",
                recipient=None,
                timestamp=datetime.now(),
                payload={
                    "agent_id": agent_id,
                    "status": status.value,
                    "capabilities": [cap.name for cap in capabilities]
                }
            )
        )
    
    async def unregister_agent(self, agent_id: str):
        """Unregister an agent"""
        if agent_id in self.agents:
            del self.agents[agent_id]
            logger.info(f"Unregistered agent: {agent_id}")
            
            # Notify other agents
            await self.broadcast_message(
                A2AMessage(
                    id=str(uuid.uuid4()),
                    type=A2AMessageType.STATUS_UPDATE,
                    sender="system",
                    recipient=None,
                    timestamp=datetime.now(),
                    payload={
                        "agent_id": agent_id,
                        "status": AgentStatus.OFFLINE.value
                    }
                )
            )
    
    async def send_message(self, message: A2AMessage) -> bool:
        """Send a message to a specific agent or broadcast"""
        try:
            if message.recipient:
                # Send to specific agent
                if message.recipient in self.agents:
                    await self.agents[message.recipient]["message_queue"].put(message)
                    logger.debug(f"Sent message {message.id} to {message.recipient}")
                    return True
                else:
                    logger.warning(f"Recipient {message.recipient} not found")
                    return False
            else:
                # Broadcast to all agents
                await self.broadcast_message(message)
                return True
        except Exception as e:
            logger.error(f"Error sending message: {e}")
            return False
    
    async def broadcast_message(self, message: A2AMessage):
        """Broadcast message to all agents"""
        for agent_id, agent_data in self.agents.items():
            if agent_id != message.sender:  # Don't send to sender
                await agent_data["message_queue"].put(message)
        logger.debug(f"Broadcasted message {message.id}")
    
    async def create_task(self, task: Task) -> str:
        """Create a new task and assign to appropriate agent"""
        self.active_tasks[task.id] = task
        await self.task_queue.put(task)
        logger.info(f"Created task: {task.id} - {task.title}")
        return task.id
    
    async def get_agent_status(self, agent_id: str) -> Optional[Dict[str, Any]]:
        """Get status of a specific agent"""
        if agent_id in self.agents:
            agent_data = self.agents[agent_id]
            return {
                "id": agent_id,
                "status": agent_data["status"].value,
                "capabilities": [cap.name for cap in agent_data["capabilities"]],
                "last_heartbeat": agent_data["last_heartbeat"].isoformat()
            }
        return None
    
    async def get_all_agents_status(self) -> List[Dict[str, Any]]:
        """Get status of all agents"""
        return [await self.get_agent_status(agent_id) for agent_id in self.agents.keys()]
    
    async def get_active_tasks(self) -> List[Dict[str, Any]]:
        """Get all active tasks"""
        return [task.to_dict() for task in self.active_tasks.values()]
    
    def register_message_handler(self, message_type: A2AMessageType, handler: Callable):
        """Register a message handler for specific message type"""
        if message_type not in self.message_handlers:
            self.message_handlers[message_type] = []
        self.message_handlers[message_type].append(handler)
        logger.info(f"Registered handler for {message_type.value}")
    
    async def _message_processor(self):
        """Process incoming messages"""
        while self.running:
            try:
                # Process messages from the main queue
                if not self.message_queue.empty():
                    message = await self.message_queue.get()
                    await self._handle_message(message)
                
                # Process messages from agent queues
                for agent_id, agent_data in self.agents.items():
                    if not agent_data["message_queue"].empty():
                        message = await agent_data["message_queue"].get()
                        await self._handle_message(message)
                
                await asyncio.sleep(0.1)  # Small delay to prevent busy waiting
            except Exception as e:
                logger.error(f"Error in message processor: {e}")
                await asyncio.sleep(1)
    
    async def _task_processor(self):
        """Process task assignments"""
        while self.running:
            try:
                if not self.task_queue.empty():
                    task = await self.task_queue.get()
                    await self._assign_task(task)
                await asyncio.sleep(0.1)
            except Exception as e:
                logger.error(f"Error in task processor: {e}")
                await asyncio.sleep(1)
    
    async def _heartbeat_monitor(self):
        """Monitor agent heartbeats"""
        while self.running:
            try:
                current_time = datetime.now()
                for agent_id, agent_data in self.agents.items():
                    time_since_heartbeat = (current_time - agent_data["last_heartbeat"]).total_seconds()
                    if time_since_heartbeat > 60:  # 60 seconds timeout
                        logger.warning(f"Agent {agent_id} heartbeat timeout")
                        agent_data["status"] = AgentStatus.OFFLINE
                
                await asyncio.sleep(30)  # Check every 30 seconds
            except Exception as e:
                logger.error(f"Error in heartbeat monitor: {e}")
                await asyncio.sleep(30)
    
    async def _handle_message(self, message: A2AMessage):
        """Handle incoming message"""
        try:
            # Call registered handlers
            if message.type in self.message_handlers:
                for handler in self.message_handlers[message.type]:
                    await handler(message)
            
            # Handle heartbeat
            if message.type == A2AMessageType.HEARTBEAT:
                await self._handle_heartbeat(message)
            
            logger.debug(f"Handled message: {message.id} ({message.type.value})")
        except Exception as e:
            logger.error(f"Error handling message {message.id}: {e}")
    
    async def _assign_task(self, task: Task):
        """Assign task to appropriate agent"""
        best_agent = None
        best_score = 0
        
        for agent_id, agent_data in self.agents.items():
            if agent_data["status"] != AgentStatus.IDLE:
                continue
            
            # Calculate compatibility score
            score = 0
            agent_capabilities = [cap.name for cap in agent_data["capabilities"]]
            
            for required_cap in task.required_capabilities:
                if required_cap in agent_capabilities:
                    score += 1
            
            if score > best_score:
                best_score = score
                best_agent = agent_id
        
        if best_agent:
            # Assign task to best agent
            await self.send_message(
                A2AMessage(
                    id=str(uuid.uuid4()),
                    type=A2AMessageType.TASK_DELEGATION,
                    sender="system",
                    recipient=best_agent,
                    timestamp=datetime.now(),
                    payload={
                        "task": task.to_dict()
                    }
                )
            )
            logger.info(f"Assigned task {task.id} to agent {best_agent}")
        else:
            logger.warning(f"No available agent for task {task.id}")
    
    async def _handle_heartbeat(self, message: A2AMessage):
        """Handle heartbeat message"""
        agent_id = message.sender
        if agent_id in self.agents:
            self.agents[agent_id]["last_heartbeat"] = datetime.now()
            self.agents[agent_id]["status"] = AgentStatus.IDLE
    
    def _register_default_handlers(self):
        """Register default message handlers"""
        
        async def handle_task_response(message: A2AMessage):
            """Handle task response"""
            task_id = message.payload.get("task_id")
            if task_id in self.active_tasks:
                logger.info(f"Received response for task {task_id}")
                # Remove completed task
                del self.active_tasks[task_id]
        
        async def handle_status_update(message: A2AMessage):
            """Handle status update"""
            agent_id = message.payload.get("agent_id")
            status = message.payload.get("status")
            if agent_id in self.agents:
                self.agents[agent_id]["status"] = AgentStatus(status)
                logger.info(f"Agent {agent_id} status updated to {status}")
        
        self.register_message_handler(A2AMessageType.TASK_RESPONSE, handle_task_response)
        self.register_message_handler(A2AMessageType.STATUS_UPDATE, handle_status_update)
