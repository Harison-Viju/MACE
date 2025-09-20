"""
Specialized Service Agents - Handle specific domains
"""

import asyncio
import json
import logging
from typing import Dict, Any, List, Optional
from datetime import datetime
import uuid

from protocols.mcp_server import MCPServer
from protocols.a2a_protocol import A2AProtocol, A2AMessage, A2AMessageType, Task, TaskPriority, AgentCapability, AgentStatus
from utils.logger import get_logger

logger = get_logger(__name__)


class BaseServiceAgent:
    """Base class for specialized service agents"""
    
    def __init__(self, agent_id: str, agent_type: str, mcp_server: MCPServer, a2a_protocol: A2AProtocol):
        self.agent_id = agent_id
        self.agent_type = agent_type
        self.mcp_server = mcp_server
        self.a2a_protocol = a2a_protocol
        self.capabilities: List[AgentCapability] = []
        self.status = AgentStatus.IDLE
        self.current_task: Optional[Task] = None
        self.task_history: List[Dict[str, Any]] = []
        self.running = False
        
    async def initialize(self):
        """Initialize the agent"""
        logger.info(f"Initializing {self.agent_type} agent: {self.agent_id}")
        
        # Register with A2A protocol
        await self.a2a_protocol.register_agent(self.agent_id, self.capabilities, self.status)
        
        # Register message handlers
        self.a2a_protocol.register_message_handler(
            A2AMessageType.TASK_DELEGATION,
            self._handle_task_delegation
        )
        
        self.running = True
        logger.info(f"{self.agent_type} agent {self.agent_id} initialized successfully")
    
    async def shutdown(self):
        """Shutdown the agent"""
        logger.info(f"Shutting down {self.agent_type} agent: {self.agent_id}")
        self.running = False
        await self.a2a_protocol.unregister_agent(self.agent_id)
        logger.info(f"{self.agent_type} agent {self.agent_id} shutdown complete")
    
    async def _handle_task_delegation(self, message: A2AMessage):
        """Handle task delegation"""
        try:
            task_data = message.payload.get("task")
            task = Task(**task_data)
            
            logger.info(f"Agent {self.agent_id} received task: {task.id}")
            
            # Check if agent can handle this task
            if await self._can_handle_task(task):
                self.current_task = task
                self.status = AgentStatus.BUSY
                
                # Process task
                response = await self._process_task(task)
                
                # Send response back
                await self._send_task_response(task.id, response)
                
                # Update status
                self.status = AgentStatus.IDLE
                self.current_task = None
                
                # Add to history
                self.task_history.append({
                    "task_id": task.id,
                    "response": response,
                    "timestamp": datetime.now().isoformat()
                })
            else:
                logger.warning(f"Agent {self.agent_id} cannot handle task {task.id}")
                
        except Exception as e:
            logger.error(f"Error handling task delegation: {e}")
            self.status = AgentStatus.ERROR
    
    async def _can_handle_task(self, task: Task) -> bool:
        """Check if agent can handle the task"""
        agent_capabilities = [cap.name for cap in self.capabilities]
        return any(cap in agent_capabilities for cap in task.required_capabilities)
    
    async def _process_task(self, task: Task) -> str:
        """Process the assigned task - to be implemented by subclasses"""
        raise NotImplementedError("Subclasses must implement _process_task")
    
    async def _send_task_response(self, task_id: str, response: str):
        """Send task response back to orchestrator"""
        message = A2AMessage(
            id=str(uuid.uuid4()),
            type=A2AMessageType.TASK_RESPONSE,
            sender=self.agent_id,
            recipient="orchestrator",
            timestamp=datetime.now(),
            payload={
                "task_id": task_id,
                "response": response,
                "agent_id": self.agent_id
            }
        )
        
        await self.a2a_protocol.send_message(message)
        logger.info(f"Sent task response for {task_id}")
    
    async def send_heartbeat(self):
        """Send heartbeat to maintain connection"""
        message = A2AMessage(
            id=str(uuid.uuid4()),
            type=A2AMessageType.HEARTBEAT,
            sender=self.agent_id,
            recipient=None,
            timestamp=datetime.now(),
            payload={"status": self.status.value}
        )
        
        await self.a2a_protocol.send_message(message)


class TechnicalSupportAgent(BaseServiceAgent):
    """Technical Support Agent - Handles technical issues and bug reports"""
    
    def __init__(self, agent_id: str, mcp_server: MCPServer, a2a_protocol: A2AProtocol):
        super().__init__(agent_id, "technical_support", mcp_server, a2a_protocol)
        
        self.capabilities = [
            AgentCapability(
                name="technical_support",
                description="Provide technical support and troubleshooting",
                parameters={"issue_type": "string", "severity": "string"},
                handler=self._handle_technical_issue
            ),
            AgentCapability(
                name="bug_reporting",
                description="Create and manage bug reports",
                parameters={"bug_description": "string", "steps_to_reproduce": "string"},
                handler=self._handle_bug_report
            ),
            AgentCapability(
                name="system_diagnostics",
                description="Perform system diagnostics",
                parameters={"system_info": "object"},
                handler=self._perform_diagnostics
            )
        ]
    
    async def _process_task(self, task: Task) -> str:
        """Process technical support task"""
        try:
            customer_id = task.context.get("customer_id")
            message = task.context.get("message", "")
            
            # Analyze the technical issue
            issue_analysis = await self._analyze_technical_issue(message)
            
            # Search knowledge base for solutions
            solutions = await self._search_technical_solutions(issue_analysis)
            
            # Generate response
            response = await self._generate_technical_response(issue_analysis, solutions, customer_id)
            
            return response
            
        except Exception as e:
            logger.error(f"Error processing technical support task: {e}")
            return f"I apologize, but I encountered an error while processing your technical request: {str(e)}"
    
    async def _analyze_technical_issue(self, message: str) -> Dict[str, Any]:
        """Analyze technical issue from customer message"""
        # Simple keyword-based analysis
        message_lower = message.lower()
        
        issue_types = {
            "login": ["login", "sign in", "authentication", "password"],
            "performance": ["slow", "lag", "freeze", "crash", "performance"],
            "feature": ["feature", "function", "button", "menu", "option"],
            "integration": ["api", "webhook", "integration", "connect"],
            "data": ["data", "export", "import", "backup", "sync"]
        }
        
        detected_issues = []
        for issue_type, keywords in issue_types.items():
            if any(keyword in message_lower for keyword in keywords):
                detected_issues.append(issue_type)
        
        return {
            "issues": detected_issues,
            "severity": "high" if any(word in message_lower for word in ["urgent", "critical", "broken"]) else "medium",
            "message": message
        }
    
    async def _search_technical_solutions(self, issue_analysis: Dict[str, Any]) -> List[str]:
        """Search for technical solutions"""
        # Mock implementation - in real scenario, this would search a knowledge base
        solutions = []
        
        for issue in issue_analysis["issues"]:
            if issue == "login":
                solutions.append("Try clearing your browser cache and cookies, then attempt to log in again.")
                solutions.append("If the issue persists, try resetting your password using the 'Forgot Password' link.")
            elif issue == "performance":
                solutions.append("Try refreshing the page or restarting your browser.")
                solutions.append("Check your internet connection and try again.")
            elif issue == "feature":
                solutions.append("Make sure you're using the latest version of the application.")
                solutions.append("Try logging out and logging back in to refresh your session.")
            else:
                solutions.append("Please provide more details about the specific issue you're experiencing.")
        
        return solutions
    
    async def _generate_technical_response(self, issue_analysis: Dict[str, Any], solutions: List[str], customer_id: str) -> str:
        """Generate technical support response"""
        if not solutions:
            return "I understand you're experiencing a technical issue. Could you please provide more specific details about what's happening?"
        
        response = f"Thank you for contacting technical support. I've analyzed your issue and here are some solutions:\n\n"
        
        for i, solution in enumerate(solutions, 1):
            response += f"{i}. {solution}\n"
        
        response += "\nIf these solutions don't resolve your issue, please let me know and I'll escalate your case to our senior technical team."
        
        return response
    
    async def _handle_technical_issue(self, issue_type: str, severity: str, **kwargs) -> str:
        """Handle technical issue"""
        return f"Handling {severity} {issue_type} issue"
    
    async def _handle_bug_report(self, bug_description: str, steps_to_reproduce: str, **kwargs) -> str:
        """Handle bug report"""
        return f"Bug report created: {bug_description}"
    
    async def _perform_diagnostics(self, system_info: Dict[str, Any], **kwargs) -> str:
        """Perform system diagnostics"""
        return f"Diagnostics completed for system: {system_info}"


class BillingSupportAgent(BaseServiceAgent):
    """Billing Support Agent - Handles billing inquiries and payment issues"""
    
    def __init__(self, agent_id: str, mcp_server: MCPServer, a2a_protocol: A2AProtocol):
        super().__init__(agent_id, "billing_support", mcp_server, a2a_protocol)
        
        self.capabilities = [
            AgentCapability(
                name="billing_support",
                description="Handle billing inquiries and payment issues",
                parameters={"inquiry_type": "string", "amount": "number"},
                handler=self._handle_billing_inquiry
            ),
            AgentCapability(
                name="payment_processing",
                description="Process payments and refunds",
                parameters={"payment_method": "string", "amount": "number"},
                handler=self._process_payment
            ),
            AgentCapability(
                name="invoice_management",
                description="Manage invoices and billing statements",
                parameters={"invoice_id": "string", "action": "string"},
                handler=self._manage_invoice
            )
        ]
    
    async def _process_task(self, task: Task) -> str:
        """Process billing support task"""
        try:
            customer_id = task.context.get("customer_id")
            message = task.context.get("message", "")
            
            # Analyze billing inquiry
            inquiry_analysis = await self._analyze_billing_inquiry(message)
            
            # Get customer billing information
            billing_info = await self._get_billing_info(customer_id)
            
            # Generate response
            response = await self._generate_billing_response(inquiry_analysis, billing_info)
            
            return response
            
        except Exception as e:
            logger.error(f"Error processing billing support task: {e}")
            return f"I apologize, but I encountered an error while processing your billing request: {str(e)}"
    
    async def _analyze_billing_inquiry(self, message: str) -> Dict[str, Any]:
        """Analyze billing inquiry"""
        message_lower = message.lower()
        
        inquiry_types = {
            "payment": ["payment", "charge", "bill", "invoice"],
            "refund": ["refund", "return", "cancel", "money back"],
            "subscription": ["subscription", "plan", "upgrade", "downgrade"],
            "dispute": ["dispute", "wrong", "error", "mistake"]
        }
        
        detected_inquiries = []
        for inquiry_type, keywords in inquiry_types.items():
            if any(keyword in message_lower for keyword in keywords):
                detected_inquiries.append(inquiry_type)
        
        return {
            "inquiries": detected_inquiries,
            "urgency": "high" if any(word in message_lower for word in ["urgent", "immediately"]) else "normal",
            "message": message
        }
    
    async def _get_billing_info(self, customer_id: str) -> Dict[str, Any]:
        """Get customer billing information"""
        # Mock implementation
        return {
            "customer_id": customer_id,
            "current_plan": "Premium",
            "next_billing_date": "2024-02-01",
            "amount_due": 29.99,
            "payment_method": "Credit Card ending in 1234",
            "billing_address": "123 Main St, City, State"
        }
    
    async def _generate_billing_response(self, inquiry_analysis: Dict[str, Any], billing_info: Dict[str, Any]) -> str:
        """Generate billing support response"""
        response = f"Thank you for your billing inquiry. Here's your current billing information:\n\n"
        response += f"Current Plan: {billing_info['current_plan']}\n"
        response += f"Next Billing Date: {billing_info['next_billing_date']}\n"
        response += f"Amount Due: ${billing_info['amount_due']}\n"
        response += f"Payment Method: {billing_info['payment_method']}\n\n"
        
        if "refund" in inquiry_analysis["inquiries"]:
            response += "For refund requests, please provide your order number and reason for the refund. I'll process this for you.\n"
        elif "subscription" in inquiry_analysis["inquiries"]:
            response += "For subscription changes, I can help you upgrade or downgrade your plan. What changes would you like to make?\n"
        elif "dispute" in inquiry_analysis["inquiries"]:
            response += "For billing disputes, I'll need to review your account. Please provide details about the specific charge you're disputing.\n"
        else:
            response += "Is there anything specific about your billing that I can help you with?\n"
        
        return response
    
    async def _handle_billing_inquiry(self, inquiry_type: str, amount: float, **kwargs) -> str:
        """Handle billing inquiry"""
        return f"Processing {inquiry_type} inquiry for ${amount}"
    
    async def _process_payment(self, payment_method: str, amount: float, **kwargs) -> str:
        """Process payment"""
        return f"Processing ${amount} payment via {payment_method}"
    
    async def _manage_invoice(self, invoice_id: str, action: str, **kwargs) -> str:
        """Manage invoice"""
        return f"Managing invoice {invoice_id}: {action}"


class ProductInfoAgent(BaseServiceAgent):
    """Product Information Agent - Provides product information and guidance"""
    
    def __init__(self, agent_id: str, mcp_server: MCPServer, a2a_protocol: A2AProtocol):
        super().__init__(agent_id, "product_info", mcp_server, a2a_protocol)
        
        self.capabilities = [
            AgentCapability(
                name="product_knowledge",
                description="Provide product information and features",
                parameters={"product": "string", "feature": "string"},
                handler=self._provide_product_info
            ),
            AgentCapability(
                name="documentation",
                description="Access and provide documentation",
                parameters={"doc_type": "string", "topic": "string"},
                handler=self._provide_documentation
            ),
            AgentCapability(
                name="tutorial_guidance",
                description="Provide step-by-step guidance",
                parameters={"tutorial_type": "string", "skill_level": "string"},
                handler=self._provide_tutorial
            )
        ]
    
    async def _process_task(self, task: Task) -> str:
        """Process product information task"""
        try:
            customer_id = task.context.get("customer_id")
            message = task.context.get("message", "")
            
            # Analyze information request
            request_analysis = await self._analyze_info_request(message)
            
            # Search knowledge base
            information = await self._search_product_knowledge(request_analysis)
            
            # Generate response
            response = await self._generate_info_response(request_analysis, information)
            
            return response
            
        except Exception as e:
            logger.error(f"Error processing product info task: {e}")
            return f"I apologize, but I encountered an error while retrieving product information: {str(e)}"
    
    async def _analyze_info_request(self, message: str) -> Dict[str, Any]:
        """Analyze information request"""
        message_lower = message.lower()
        
        request_types = {
            "feature": ["feature", "function", "capability", "what can"],
            "tutorial": ["how to", "tutorial", "guide", "step by step"],
            "comparison": ["compare", "difference", "vs", "better"],
            "pricing": ["price", "cost", "plan", "subscription"]
        }
        
        detected_requests = []
        for request_type, keywords in request_types.items():
            if any(keyword in message_lower for keyword in keywords):
                detected_requests.append(request_type)
        
        return {
            "requests": detected_requests,
            "complexity": "high" if len(detected_requests) > 1 else "medium",
            "message": message
        }
    
    async def _search_product_knowledge(self, request_analysis: Dict[str, Any]) -> List[str]:
        """Search product knowledge base"""
        # Mock implementation
        information = []
        
        for request in request_analysis["requests"]:
            if request == "feature":
                information.append("Our platform offers advanced analytics, real-time collaboration, and automated workflows.")
            elif request == "tutorial":
                information.append("Here's a step-by-step guide to get started: 1) Create your account, 2) Set up your first project, 3) Invite team members.")
            elif request == "comparison":
                information.append("Our platform offers more features than competitors, with better integration capabilities and 24/7 support.")
            elif request == "pricing":
                information.append("We offer three plans: Basic ($9/month), Pro ($29/month), and Enterprise ($99/month).")
        
        return information
    
    async def _generate_info_response(self, request_analysis: Dict[str, Any], information: List[str]) -> str:
        """Generate product information response"""
        if not information:
            return "I'd be happy to help you with product information. Could you please be more specific about what you'd like to know?"
        
        response = "Here's the information you requested:\n\n"
        
        for i, info in enumerate(information, 1):
            response += f"{i}. {info}\n"
        
        response += "\nWould you like me to provide more details about any of these topics?"
        
        return response
    
    async def _provide_product_info(self, product: str, feature: str, **kwargs) -> str:
        """Provide product information"""
        return f"Product info for {product}: {feature}"
    
    async def _provide_documentation(self, doc_type: str, topic: str, **kwargs) -> str:
        """Provide documentation"""
        return f"Documentation for {doc_type}: {topic}"
    
    async def _provide_tutorial(self, tutorial_type: str, skill_level: str, **kwargs) -> str:
        """Provide tutorial guidance"""
        return f"Tutorial for {tutorial_type} ({skill_level} level)"
