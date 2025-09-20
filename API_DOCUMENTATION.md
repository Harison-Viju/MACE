# MACE API Documentation

This document provides comprehensive documentation for the MACE (Multi-Agent Customer Experience Orchestrator) API.

## 🌐 Base URL

- **Development**: `http://localhost:8000`
- **Production**: `https://your-backend-url.com`

## 📋 API Overview

The MACE API provides endpoints for:
- **Chat Interface**: Customer message processing
- **Agent Management**: Agent status and capabilities
- **Analytics**: Performance metrics and insights
- **Health Monitoring**: System health checks
- **WebSocket**: Real-time communication

## 🔐 Authentication

Currently, the API is open for development. For production deployment, implement:
- API key authentication
- JWT token validation
- Rate limiting

## 📡 Endpoints

### Chat API

#### Send Message
```http
POST /api/chat
```

**Request Body:**
```json
{
  "message": "I need help with my account",
  "customer_id": "customer-123",
  "session_id": "session-456",
  "context": {
    "previous_messages": [],
    "user_preferences": {}
  }
}
```

**Response:**
```json
{
  "response": "I'd be happy to help you with your account. What specific issue are you experiencing?",
  "task_id": "task-789",
  "intent": "account_help",
  "agent_used": "technical_support",
  "timestamp": "2024-01-01T12:00:00Z",
  "confidence": 0.95
}
```

#### Get Chat History
```http
GET /api/chat/history/{customer_id}?limit=50
```

**Response:**
```json
{
  "customer_id": "customer-123",
  "chat_history": [
    {
      "session_id": "session-456",
      "message": "I need help with my account",
      "timestamp": "2024-01-01T12:00:00Z",
      "sender": "customer"
    }
  ],
  "total_messages": 1
}
```

#### Get Customer Context
```http
GET /api/chat/context/{customer_id}
```

**Response:**
```json
{
  "customer_id": "customer-123",
  "context": {
    "sessions": {
      "session-456": {
        "messages": [],
        "start_time": "2024-01-01T12:00:00Z"
      }
    },
    "customer_profile": {
      "customer_id": "customer-123",
      "name": "John Doe",
      "tier": "premium"
    }
  },
  "active_sessions": 1
}
```

#### Submit Feedback
```http
POST /api/chat/feedback
```

**Request Body:**
```json
{
  "task_id": "task-789",
  "rating": 5,
  "comment": "Very helpful response!",
  "customer_id": "customer-123"
}
```

**Response:**
```json
{
  "message": "Feedback submitted successfully",
  "feedback_id": "FB-12345",
  "feedback": {
    "task_id": "task-789",
    "customer_id": "customer-123",
    "rating": 5,
    "comment": "Very helpful response!",
    "timestamp": "2024-01-01T12:00:00Z"
  }
}
```

### Agents API

#### Get All Agents
```http
GET /api/agents
```

**Response:**
```json
[
  {
    "agent_id": "orchestrator",
    "agent_type": "orchestrator",
    "status": "idle",
    "capabilities": ["task_delegation", "response_coordination"],
    "last_heartbeat": "2024-01-01T12:00:00Z",
    "current_task": null,
    "tasks_completed": 15
  }
]
```

#### Get Agent Details
```http
GET /api/agents/{agent_id}
```

**Response:**
```json
{
  "agent_id": "technical_support",
  "agent_type": "technical_support",
  "status": "busy",
  "capabilities": ["technical_support", "bug_reporting"],
  "last_heartbeat": "2024-01-01T12:00:00Z",
  "current_task": "task-789",
  "tasks_completed": 42
}
```

#### Get Agent Capabilities
```http
GET /api/agents/{agent_id}/capabilities
```

**Response:**
```json
[
  {
    "name": "technical_support",
    "description": "Provide technical support and troubleshooting",
    "parameters": {
      "issue_type": "string",
      "severity": "string"
    }
  }
]
```

#### Get Agent Tasks
```http
GET /api/agents/{agent_id}/tasks?limit=20
```

**Response:**
```json
{
  "agent_id": "technical_support",
  "tasks": [
    {
      "task_id": "task-789",
      "response": "I've identified the issue...",
      "timestamp": "2024-01-01T12:00:00Z"
    }
  ],
  "total_tasks": 1
}
```

#### Send Heartbeat
```http
POST /api/agents/{agent_id}/heartbeat
```

**Response:**
```json
{
  "message": "Heartbeat sent successfully",
  "agent_id": "technical_support"
}
```

#### Get Active Tasks
```http
GET /api/agents/active/tasks
```

**Response:**
```json
{
  "active_tasks": [
    {
      "id": "task-789",
      "title": "Handle technical support request",
      "description": "Customer needs help with login issue",
      "priority": "medium",
      "required_capabilities": ["technical_support"],
      "context": {
        "customer_id": "customer-123",
        "intent": "technical_support"
      }
    }
  ],
  "total_active": 1
}
```

#### Get Agents Summary
```http
GET /api/agents/stats/summary
```

**Response:**
```json
{
  "total_agents": 5,
  "active_agents": 3,
  "busy_agents": 1,
  "offline_agents": 1,
  "active_tasks": 2,
  "total_capabilities": 12,
  "capabilities": ["technical_support", "billing_support", "product_info"]
}
```

### Analytics API

#### Get Metrics
```http
GET /api/analytics/metrics?metric_type=system&hours=24
```

**Response:**
```json
[
  {
    "metric_name": "total_customers",
    "value": 150,
    "unit": "count",
    "timestamp": "2024-01-01T12:00:00Z"
  },
  {
    "metric_name": "average_response_time",
    "value": 2.3,
    "unit": "seconds",
    "timestamp": "2024-01-01T12:00:00Z"
  }
]
```

#### Get Performance Report
```http
GET /api/analytics/performance?period=24h
```

**Response:**
```json
{
  "period": "24h",
  "total_requests": 1250,
  "average_response_time": 2.3,
  "success_rate": 94.5,
  "agent_utilization": {
    "technical_support": 75.0,
    "billing_support": 45.0,
    "product_info": 60.0
  },
  "intent_distribution": {
    "technical_support": 450,
    "billing": 300,
    "product_info": 250,
    "account_help": 200,
    "general_inquiry": 50
  },
  "customer_satisfaction": 4.2
}
```

#### Get Intent Analytics
```http
GET /api/analytics/intents
```

**Response:**
```json
{
  "intent_distribution": {
    "technical_support": 450,
    "billing": 300,
    "product_info": 250
  },
  "intent_percentages": {
    "technical_support": 36.0,
    "billing": 24.0,
    "product_info": 20.0
  },
  "total_intents": 1250,
  "unique_intents": 5,
  "top_intents": [
    ["technical_support", 450],
    ["billing", 300],
    ["product_info", 250]
  ]
}
```

#### Get Agent Performance
```http
GET /api/analytics/agents/performance
```

**Response:**
```json
{
  "agent_performance": {
    "technical_support": {
      "agent_id": "technical_support",
      "status": "idle",
      "total_tasks": 450,
      "average_response_time": 2.1,
      "success_rate": 96.0,
      "capabilities": ["technical_support", "bug_reporting"],
      "last_heartbeat": "2024-01-01T12:00:00Z"
    }
  },
  "summary": {
    "total_agents": 5,
    "active_agents": 4,
    "average_tasks_per_agent": 250.0
  }
}
```

#### Get Trends
```http
GET /api/analytics/trends?metric=requests&days=7
```

**Response:**
```json
{
  "metric": "requests",
  "period_days": 7,
  "trends": [
    {
      "date": "2024-01-01T00:00:00Z",
      "value": 120,
      "metric": "requests"
    }
  ],
  "summary": {
    "min_value": 100,
    "max_value": 200,
    "avg_value": 150.0,
    "trend_direction": "increasing"
  }
}
```

#### Get Dashboard Data
```http
GET /api/analytics/dashboard
```

**Response:**
```json
{
  "metrics": [...],
  "performance": {...},
  "intents": {...},
  "agent_performance": {...},
  "last_updated": "2024-01-01T12:00:00Z"
}
```

### Health API

#### Basic Health Check
```http
GET /api/health
```

**Response:**
```json
{
  "status": "healthy",
  "timestamp": "2024-01-01T12:00:00Z",
  "version": "1.0.0",
  "uptime": "2h 15m 30s",
  "components": {
    "orchestrator": {
      "status": "healthy",
      "message": "Orchestrator agent is running",
      "last_check": "2024-01-01T12:00:00Z"
    }
  }
}
```

#### Detailed Health Check
```http
GET /api/health/detailed
```

**Response:**
```json
{
  "overall_status": "healthy",
  "timestamp": "2024-01-01T12:00:00Z",
  "components": {...},
  "system_metrics": {
    "cpu_usage": 45.2,
    "memory_usage": 67.8,
    "disk_usage": 23.1,
    "network_io": "normal",
    "active_connections": 15
  },
  "agents": [...],
  "recommendations": ["All systems are operating normally"]
}
```

#### Component Health Check
```http
GET /api/health/components/{component_name}
```

**Response:**
```json
{
  "component": "orchestrator",
  "status": "healthy",
  "message": "Orchestrator agent is running",
  "last_check": "2024-01-01T12:00:00Z",
  "details": {
    "agent_id": "orchestrator",
    "active_agents": 5,
    "conversation_contexts": 10
  }
}
```

## 🔌 WebSocket API

### Connection
```javascript
const ws = new WebSocket('ws://localhost:8000/ws/client-123');
```

### Message Format
```json
{
  "type": "chat",
  "customer_id": "customer-123",
  "session_id": "session-456",
  "message": "Hello, I need help"
}
```

### Response Format
```json
{
  "response": "Hello! How can I help you today?",
  "task_id": "task-789",
  "intent": "greeting",
  "agent_used": "orchestrator",
  "timestamp": "2024-01-01T12:00:00Z"
}
```

### Status Updates
```json
{
  "type": "status",
  "agents": [...],
  "active_tasks": 2
}
```

## 📊 Error Handling

### Error Response Format
```json
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Invalid input data",
    "details": {
      "field": "customer_id",
      "issue": "Required field missing"
    }
  }
}
```

### HTTP Status Codes

- **200**: Success
- **400**: Bad Request
- **401**: Unauthorized
- **403**: Forbidden
- **404**: Not Found
- **422**: Validation Error
- **500**: Internal Server Error
- **503**: Service Unavailable

### Common Error Codes

- `VALIDATION_ERROR`: Input validation failed
- `AGENT_NOT_FOUND`: Agent doesn't exist
- `TASK_NOT_FOUND`: Task doesn't exist
- `SYSTEM_UNAVAILABLE`: System component down
- `RATE_LIMIT_EXCEEDED`: Too many requests

## 🔧 SDK Examples

### Python SDK
```python
import requests

# Send a message
response = requests.post('http://localhost:8000/api/chat', json={
    'message': 'I need help',
    'customer_id': 'customer-123'
})

print(response.json())
```

### JavaScript SDK
```javascript
// Send a message
const response = await fetch('http://localhost:8000/api/chat', {
    method: 'POST',
    headers: {
        'Content-Type': 'application/json'
    },
    body: JSON.stringify({
        message: 'I need help',
        customer_id: 'customer-123'
    })
});

const data = await response.json();
console.log(data);
```

### cURL Examples
```bash
# Send a message
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "I need help",
    "customer_id": "customer-123"
  }'

# Get agent status
curl http://localhost:8000/api/agents

# Get analytics
curl http://localhost:8000/api/analytics/metrics
```

## 📈 Rate Limits

Current rate limits (to be implemented):
- **Chat API**: 100 requests/minute per customer
- **Analytics API**: 60 requests/minute
- **Health API**: 30 requests/minute
- **Agent API**: 120 requests/minute

## 🔄 Webhooks

Webhook endpoints (to be implemented):
- **Task Completed**: `POST /webhooks/task-completed`
- **Agent Status Changed**: `POST /webhooks/agent-status`
- **System Alert**: `POST /webhooks/system-alert`

## 📝 Changelog

### Version 1.0.0
- Initial API release
- Chat interface
- Agent management
- Analytics dashboard
- Health monitoring
- WebSocket support

---

**Built with ❤️ by [Harison Viju](https://github.com/Harison-Viju)**

*Demonstrating the future of AI agent architecture with MCP and A2A protocols*
