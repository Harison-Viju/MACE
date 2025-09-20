"""
MCP (Model Context Protocol) Server Implementation
Provides tool integration and resource management for agents
"""

import asyncio
import json
import logging
from typing import Dict, Any, List, Optional, Callable
from dataclasses import dataclass
from enum import Enum

logger = logging.getLogger(__name__)


class MCPMessageType(Enum):
    """MCP message types"""
    REQUEST = "request"
    RESPONSE = "response"
    NOTIFICATION = "notification"
    ERROR = "error"


@dataclass
class MCPTool:
    """MCP tool definition"""
    name: str
    description: str
    parameters: Dict[str, Any]
    handler: Callable


@dataclass
class MCPResource:
    """MCP resource definition"""
    uri: str
    name: str
    description: str
    mime_type: str
    handler: Callable


class MCPServer:
    """MCP Server for tool integration and resource management"""
    
    def __init__(self):
        self.tools: Dict[str, MCPTool] = {}
        self.resources: Dict[str, MCPResource] = {}
        self.clients: Dict[str, Any] = {}
        self.running = False
        self.message_id = 0
        
    async def start(self):
        """Start the MCP server"""
        logger.info("Starting MCP Server...")
        
        # Register default tools
        await self._register_default_tools()
        
        # Register default resources
        await self._register_default_resources()
        
        self.running = True
        logger.info("MCP Server started successfully")
    
    async def stop(self):
        """Stop the MCP server"""
        logger.info("Stopping MCP Server...")
        self.running = False
        logger.info("MCP Server stopped")
    
    async def _register_default_tools(self):
        """Register default MCP tools"""
        
        # Knowledge Base Search Tool
        await self.register_tool(
            name="search_knowledge_base",
            description="Search the knowledge base for relevant information",
            parameters={
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "Search query"},
                    "limit": {"type": "integer", "description": "Maximum results", "default": 5}
                },
                "required": ["query"]
            },
            handler=self._search_knowledge_base
        )
        
        # Customer Profile Tool
        await self.register_tool(
            name="get_customer_profile",
            description="Retrieve customer profile information",
            parameters={
                "type": "object",
                "properties": {
                    "customer_id": {"type": "string", "description": "Customer ID"}
                },
                "required": ["customer_id"]
            },
            handler=self._get_customer_profile
        )
        
        # Ticket Creation Tool
        await self.register_tool(
            name="create_ticket",
            description="Create a new support ticket",
            parameters={
                "type": "object",
                "properties": {
                    "title": {"type": "string", "description": "Ticket title"},
                    "description": {"type": "string", "description": "Ticket description"},
                    "priority": {"type": "string", "enum": ["low", "medium", "high", "urgent"]},
                    "customer_id": {"type": "string", "description": "Customer ID"}
                },
                "required": ["title", "description", "customer_id"]
            },
            handler=self._create_ticket
        )
        
        # Sentiment Analysis Tool
        await self.register_tool(
            name="analyze_sentiment",
            description="Analyze sentiment of customer message",
            parameters={
                "type": "object",
                "properties": {
                    "text": {"type": "string", "description": "Text to analyze"}
                },
                "required": ["text"]
            },
            handler=self._analyze_sentiment
        )
        
        logger.info(f"Registered {len(self.tools)} default tools")
    
    async def _register_default_resources(self):
        """Register default MCP resources"""
        
        # Knowledge Base Resource
        await self.register_resource(
            uri="kb://knowledge-base",
            name="Knowledge Base",
            description="Customer service knowledge base",
            mime_type="application/json",
            handler=self._get_knowledge_base
        )
        
        # Agent Status Resource
        await self.register_resource(
            uri="status://agents",
            name="Agent Status",
            description="Current status of all agents",
            mime_type="application/json",
            handler=self._get_agent_status
        )
        
        logger.info(f"Registered {len(self.resources)} default resources")
    
    async def register_tool(self, name: str, description: str, parameters: Dict[str, Any], handler: Callable):
        """Register a new MCP tool"""
        tool = MCPTool(
            name=name,
            description=description,
            parameters=parameters,
            handler=handler
        )
        self.tools[name] = tool
        logger.info(f"Registered tool: {name}")
    
    async def register_resource(self, uri: str, name: str, description: str, mime_type: str, handler: Callable):
        """Register a new MCP resource"""
        resource = MCPResource(
            uri=uri,
            name=name,
            description=description,
            mime_type=mime_type,
            handler=handler
        )
        self.resources[uri] = resource
        logger.info(f"Registered resource: {uri}")
    
    async def handle_message(self, message: Dict[str, Any]) -> Dict[str, Any]:
        """Handle incoming MCP message"""
        try:
            method = message.get("method")
            params = message.get("params", {})
            message_id = message.get("id")
            
            if method == "tools/list":
                return await self._list_tools(message_id)
            elif method == "tools/call":
                return await self._call_tool(params, message_id)
            elif method == "resources/list":
                return await self._list_resources(message_id)
            elif method == "resources/read":
                return await self._read_resource(params, message_id)
            else:
                return self._create_error_response(
                    message_id, 
                    -32601, 
                    f"Method not found: {method}"
                )
                
        except Exception as e:
            logger.error(f"Error handling MCP message: {e}")
            return self._create_error_response(
                message.get("id"), 
                -32603, 
                f"Internal error: {str(e)}"
            )
    
    async def _list_tools(self, message_id: Any) -> Dict[str, Any]:
        """List available tools"""
        tools_list = []
        for tool in self.tools.values():
            tools_list.append({
                "name": tool.name,
                "description": tool.description,
                "inputSchema": tool.parameters
            })
        
        return {
            "jsonrpc": "2.0",
            "id": message_id,
            "result": {"tools": tools_list}
        }
    
    async def _call_tool(self, params: Dict[str, Any], message_id: Any) -> Dict[str, Any]:
        """Call a specific tool"""
        tool_name = params.get("name")
        arguments = params.get("arguments", {})
        
        if tool_name not in self.tools:
            return self._create_error_response(
                message_id, 
                -32601, 
                f"Tool not found: {tool_name}"
            )
        
        try:
            tool = self.tools[tool_name]
            result = await tool.handler(**arguments)
            
            return {
                "jsonrpc": "2.0",
                "id": message_id,
                "result": {
                    "content": [
                        {
                            "type": "text",
                            "text": str(result)
                        }
                    ]
                }
            }
        except Exception as e:
            logger.error(f"Error calling tool {tool_name}: {e}")
            return self._create_error_response(
                message_id, 
                -32603, 
                f"Tool execution error: {str(e)}"
            )
    
    async def _list_resources(self, message_id: Any) -> Dict[str, Any]:
        """List available resources"""
        resources_list = []
        for resource in self.resources.values():
            resources_list.append({
                "uri": resource.uri,
                "name": resource.name,
                "description": resource.description,
                "mimeType": resource.mime_type
            })
        
        return {
            "jsonrpc": "2.0",
            "id": message_id,
            "result": {"resources": resources_list}
        }
    
    async def _read_resource(self, params: Dict[str, Any], message_id: Any) -> Dict[str, Any]:
        """Read a specific resource"""
        uri = params.get("uri")
        
        if uri not in self.resources:
            return self._create_error_response(
                message_id, 
                -32601, 
                f"Resource not found: {uri}"
            )
        
        try:
            resource = self.resources[uri]
            content = await resource.handler()
            
            return {
                "jsonrpc": "2.0",
                "id": message_id,
                "result": {
                    "contents": [
                        {
                            "uri": uri,
                            "mimeType": resource.mime_type,
                            "text": str(content)
                        }
                    ]
                }
            }
        except Exception as e:
            logger.error(f"Error reading resource {uri}: {e}")
            return self._create_error_response(
                message_id, 
                -32603, 
                f"Resource read error: {str(e)}"
            )
    
    def _create_error_response(self, message_id: Any, code: int, message: str) -> Dict[str, Any]:
        """Create error response"""
        return {
            "jsonrpc": "2.0",
            "id": message_id,
            "error": {
                "code": code,
                "message": message
            }
        }
    
    # Default tool handlers
    async def _search_knowledge_base(self, query: str, limit: int = 5) -> str:
        """Search knowledge base (mock implementation)"""
        # In a real implementation, this would search a vector database
        mock_results = [
            f"Knowledge base result {i} for query: {query}"
            for i in range(min(limit, 3))
        ]
        return json.dumps(mock_results)
    
    async def _get_customer_profile(self, customer_id: str) -> str:
        """Get customer profile (mock implementation)"""
        mock_profile = {
            "customer_id": customer_id,
            "name": "John Doe",
            "email": "john.doe@example.com",
            "tier": "premium",
            "previous_tickets": 3
        }
        return json.dumps(mock_profile)
    
    async def _create_ticket(self, title: str, description: str, customer_id: str, priority: str = "medium") -> str:
        """Create support ticket (mock implementation)"""
        ticket_id = f"TICKET-{hash(title + customer_id) % 10000}"
        ticket = {
            "ticket_id": ticket_id,
            "title": title,
            "description": description,
            "customer_id": customer_id,
            "priority": priority,
            "status": "open",
            "created_at": "2024-01-01T00:00:00Z"
        }
        return json.dumps(ticket)
    
    async def _analyze_sentiment(self, text: str) -> str:
        """Analyze sentiment (mock implementation)"""
        # Simple mock sentiment analysis
        positive_words = ["good", "great", "excellent", "happy", "satisfied"]
        negative_words = ["bad", "terrible", "awful", "angry", "frustrated"]
        
        text_lower = text.lower()
        positive_count = sum(1 for word in positive_words if word in text_lower)
        negative_count = sum(1 for word in negative_words if word in text_lower)
        
        if positive_count > negative_count:
            sentiment = "positive"
        elif negative_count > positive_count:
            sentiment = "negative"
        else:
            sentiment = "neutral"
        
        result = {
            "sentiment": sentiment,
            "confidence": 0.8,
            "positive_score": positive_count / len(text.split()),
            "negative_score": negative_count / len(text.split())
        }
        return json.dumps(result)
    
    # Default resource handlers
    async def _get_knowledge_base(self) -> str:
        """Get knowledge base content (mock implementation)"""
        kb_content = {
            "articles": [
                {"id": 1, "title": "How to reset password", "content": "..."},
                {"id": 2, "title": "Billing questions", "content": "..."},
                {"id": 3, "title": "Technical support", "content": "..."}
            ]
        }
        return json.dumps(kb_content)
    
    async def _get_agent_status(self) -> str:
        """Get agent status (mock implementation)"""
        status = {
            "active_agents": 5,
            "total_agents": 8,
            "agents": [
                {"name": "orchestrator", "status": "active", "load": 0.3},
                {"name": "technical_support", "status": "active", "load": 0.7},
                {"name": "billing_support", "status": "active", "load": 0.2},
                {"name": "memory_agent", "status": "active", "load": 0.1},
                {"name": "analytics_agent", "status": "active", "load": 0.4}
            ]
        }
        return json.dumps(status)
