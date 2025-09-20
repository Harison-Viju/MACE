"""
MACE - Multi-Agent Customer Experience Orchestrator
Main application entry point
"""

import asyncio
import logging
from contextlib import asynccontextmanager
from typing import Dict, Any

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
import uvicorn

from api.routes import chat, agents, analytics, health
from protocols.mcp_server import MCPServer
from protocols.a2a_protocol import A2AProtocol
from agents.orchestrator import LeadOrchestratorAgent
from utils.config import get_settings
from utils.logger import setup_logging

# Global settings
settings = get_settings()
setup_logging(settings.LOG_LEVEL)

# Global agent manager
agent_manager = None
mcp_server = None
a2a_protocol = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager"""
    global agent_manager, mcp_server, a2a_protocol
    
    # Startup
    logging.info("Starting MACE application...")
    
    # Initialize MCP Server
    mcp_server = MCPServer()
    await mcp_server.start()
    
    # Initialize A2A Protocol
    a2a_protocol = A2AProtocol()
    await a2a_protocol.start()
    
    # Initialize Lead Orchestrator Agent
    agent_manager = LeadOrchestratorAgent(
        mcp_server=mcp_server,
        a2a_protocol=a2a_protocol
    )
    await agent_manager.initialize()
    
    # Inject dependencies into route modules
    chat.set_orchestrator_agent(agent_manager)
    agents.set_orchestrator_agent(agent_manager)
    agents.set_a2a_protocol(a2a_protocol)
    analytics.set_orchestrator_agent(agent_manager)
    analytics.set_a2a_protocol(a2a_protocol)
    health.set_orchestrator_agent(agent_manager)
    health.set_a2a_protocol(a2a_protocol)
    health.set_mcp_server(mcp_server)
    
    logging.info("MACE application started successfully!")
    
    yield
    
    # Shutdown
    logging.info("Shutting down MACE application...")
    if agent_manager:
        await agent_manager.shutdown()
    if a2a_protocol:
        await a2a_protocol.stop()
    if mcp_server:
        await mcp_server.stop()
    logging.info("MACE application shutdown complete!")

# Create FastAPI application
app = FastAPI(
    title="MACE - Multi-Agent Customer Experience Orchestrator",
    description="Intelligent customer service ecosystem using multiple AI agents",
    version="1.0.0",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routes
app.include_router(chat.router, prefix="/api/chat", tags=["chat"])
app.include_router(agents.router, prefix="/api/agents", tags=["agents"])
app.include_router(analytics.router, prefix="/api/analytics", tags=["analytics"])
app.include_router(health.router, prefix="/api/health", tags=["health"])

# Inject dependencies into route modules
chat.set_orchestrator_agent = lambda agent: setattr(chat, 'orchestrator_agent', agent)
agents.set_orchestrator_agent = lambda agent: setattr(agents, 'orchestrator_agent', agent)
agents.set_a2a_protocol = lambda protocol: setattr(agents, 'a2a_protocol', protocol)
analytics.set_orchestrator_agent = lambda agent: setattr(analytics, 'orchestrator_agent', agent)
analytics.set_a2a_protocol = lambda protocol: setattr(analytics, 'a2a_protocol', protocol)
health.set_orchestrator_agent = lambda agent: setattr(health, 'orchestrator_agent', agent)
health.set_a2a_protocol = lambda protocol: setattr(health, 'a2a_protocol', protocol)
health.set_mcp_server = lambda server: setattr(health, 'mcp_server', server)

# WebSocket connection manager
class ConnectionManager:
    def __init__(self):
        self.active_connections: Dict[str, WebSocket] = {}

    async def connect(self, websocket: WebSocket, client_id: str):
        await websocket.accept()
        self.active_connections[client_id] = websocket
        logging.info(f"Client {client_id} connected")

    def disconnect(self, client_id: str):
        if client_id in self.active_connections:
            del self.active_connections[client_id]
            logging.info(f"Client {client_id} disconnected")

    async def send_personal_message(self, message: str, client_id: str):
        if client_id in self.active_connections:
            await self.active_connections[client_id].send_text(message)

    async def broadcast(self, message: str):
        for connection in self.active_connections.values():
            await connection.send_text(message)

manager = ConnectionManager()

@app.websocket("/ws/{client_id}")
async def websocket_endpoint(websocket: WebSocket, client_id: str):
    """WebSocket endpoint for real-time communication"""
    await manager.connect(websocket, client_id)
    try:
        while True:
            data = await websocket.receive_text()
            # Process incoming WebSocket messages
            if agent_manager:
                response = await agent_manager.process_websocket_message(data, client_id)
                await manager.send_personal_message(response, client_id)
    except WebSocketDisconnect:
        manager.disconnect(client_id)

@app.get("/", response_class=HTMLResponse)
async def root():
    """Root endpoint with basic information"""
    return """
    <html>
        <head>
            <title>MACE - Multi-Agent Customer Experience Orchestrator</title>
        </head>
        <body>
            <h1>🚀 MACE - Multi-Agent Customer Experience Orchestrator</h1>
            <p>Welcome to the intelligent customer service ecosystem!</p>
            <ul>
                <li><a href="/docs">API Documentation (Swagger)</a></li>
                <li><a href="/redoc">API Documentation (ReDoc)</a></li>
                <li><a href="/api/health">Health Check</a></li>
            </ul>
            <h2>🎯 Features</h2>
            <ul>
                <li>✅ Multi-Agent Architecture</li>
                <li>✅ MCP Protocol Integration</li>
                <li>✅ A2A Agent Communication</li>
                <li>✅ Real-time WebSocket Support</li>
                <li>✅ Intelligent Ticket Routing</li>
                <li>✅ Performance Analytics</li>
            </ul>
        </body>
    </html>
    """

@app.get("/api/status")
async def get_status():
    """Get application status"""
    return {
        "status": "running",
        "version": "1.0.0",
        "agents_active": len(agent_manager.active_agents) if agent_manager else 0,
        "mcp_server_status": "running" if mcp_server else "stopped",
        "a2a_protocol_status": "running" if a2a_protocol else "stopped"
    }

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG,
        log_level=settings.LOG_LEVEL.lower()
    )
