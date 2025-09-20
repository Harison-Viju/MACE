# MACE Deployment Guide

This guide covers deploying the MACE (Multi-Agent Customer Experience Orchestrator) system using free hosting platforms.

## 🚀 Quick Start

### Local Development

1. **Clone the repository**
   ```bash
   git clone https://github.com/Harison-Viju/MACE.git
   cd MACE
   ```

2. **Test the setup**
   ```bash
   python test_setup.py
   ```

3. **Install backend dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Install frontend dependencies**
   ```bash
   cd frontend
   npm install
   cd ..
   ```

5. **Run the application**
   ```bash
   # Terminal 1: Backend
   cd backend
   python main.py
   
   # Terminal 2: Frontend
   cd frontend
   npm run dev
   ```

6. **Access the application**
   - Frontend: http://localhost:3000
   - Backend API: http://localhost:8000
   - API Documentation: http://localhost:8000/docs

## 🌐 Free Hosting Deployment

### Frontend Deployment (Vercel)

1. **Prepare for Vercel**
   ```bash
   cd frontend
   npm run build
   ```

2. **Deploy to Vercel**
   - Connect your GitHub repository to Vercel
   - Set build command: `npm run build`
   - Set output directory: `.next`
   - Set root directory: `frontend`

3. **Environment Variables**
   ```
   NEXT_PUBLIC_API_URL=https://your-backend-url.com
   NEXT_PUBLIC_WS_URL=wss://your-backend-url.com
   ```

### Backend Deployment (Replit)

1. **Create Replit Project**
   - Import from GitHub: `https://github.com/Harison-Viju/MACE.git`
   - Select Python template
   - Set working directory to `backend`

2. **Configure Replit**
   - Copy `deployment/replit.nix` to root directory
   - Set run command: `python backend/main.py`
   - Enable "Always On" for 24/7 hosting

3. **Environment Variables**
   ```
   HOST=0.0.0.0
   PORT=8000
   DEBUG=False
   DATABASE_URL=sqlite:///./mace.db
   LOG_LEVEL=INFO
   ```

### Alternative Backend Hosting (Railway/Render)

#### Railway Deployment

1. **Connect Repository**
   - Link GitHub repository to Railway
   - Set root directory to `backend`

2. **Configure Service**
   - Build command: `pip install -r requirements.txt`
   - Start command: `python main.py`
   - Port: 8000

#### Render Deployment

1. **Create Web Service**
   - Connect GitHub repository
   - Set root directory to `backend`

2. **Configure Build**
   - Build command: `pip install -r requirements.txt`
   - Start command: `python main.py`

## 🐳 Docker Deployment

### Using Docker Compose

1. **Build and run**
   ```bash
   docker-compose up -d
   ```

2. **Access services**
   - Frontend: http://localhost:3000
   - Backend: http://localhost:8000
   - Redis: localhost:6379

### Individual Docker Images

1. **Build backend image**
   ```bash
   cd backend
   docker build -t mace-backend .
   ```

2. **Build frontend image**
   ```bash
   cd frontend
   docker build -t mace-frontend .
   ```

3. **Run containers**
   ```bash
   docker run -p 8000:8000 mace-backend
   docker run -p 3000:3000 mace-frontend
   ```

## 🔧 Configuration

### Environment Variables

Create a `.env` file in the backend directory:

```bash
# AI Services
OPENAI_API_KEY=your_openai_api_key_here
HUGGINGFACE_API_KEY=your_huggingface_api_key_here

# Database
DATABASE_URL=sqlite:///./mace.db
REDIS_URL=redis://localhost:6379

# Server
HOST=0.0.0.0
PORT=8000
DEBUG=False
SECRET_KEY=your_secret_key_here

# Agent Configuration
MAX_AGENTS=10
AGENT_TIMEOUT=30
CONVERSATION_TIMEOUT=300

# Analytics
ENABLE_ANALYTICS=True
METRICS_RETENTION_DAYS=30

# Environment
ENVIRONMENT=production
LOG_LEVEL=INFO
```

### Frontend Configuration

Update `frontend/next.config.js`:

```javascript
const nextConfig = {
  env: {
    NEXT_PUBLIC_API_URL: process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000',
    NEXT_PUBLIC_WS_URL: process.env.NEXT_PUBLIC_WS_URL || 'ws://localhost:8000',
  },
};
```

## 📊 Monitoring and Analytics

### Health Checks

- **Backend Health**: `GET /api/health`
- **Detailed Health**: `GET /api/health/detailed`
- **Agent Status**: `GET /api/agents`

### Performance Metrics

- **System Metrics**: `GET /api/analytics/metrics`
- **Performance Report**: `GET /api/analytics/performance`
- **Agent Performance**: `GET /api/analytics/agents/performance`

### Logging

Logs are automatically generated and can be viewed in:
- **Development**: Console output
- **Production**: Application logs (platform-specific)

## 🔒 Security Considerations

### Production Security

1. **Environment Variables**
   - Never commit API keys to version control
   - Use secure secret management
   - Rotate keys regularly

2. **CORS Configuration**
   - Update CORS settings for production domains
   - Restrict origins to known domains

3. **Rate Limiting**
   - Implement rate limiting for API endpoints
   - Monitor for abuse patterns

4. **HTTPS**
   - Use HTTPS in production
   - Configure SSL certificates

### API Security

1. **Authentication**
   - Implement API key authentication
   - Use JWT tokens for sessions

2. **Input Validation**
   - Validate all input data
   - Sanitize user inputs

3. **Error Handling**
   - Don't expose sensitive information in errors
   - Log errors securely

## 🚨 Troubleshooting

### Common Issues

1. **Import Errors**
   ```bash
   # Ensure Python path includes backend directory
   export PYTHONPATH="${PYTHONPATH}:$(pwd)/backend"
   ```

2. **Port Conflicts**
   ```bash
   # Check if ports are available
   lsof -i :8000
   lsof -i :3000
   ```

3. **Dependency Issues**
   ```bash
   # Clear pip cache
   pip cache purge
   
   # Reinstall dependencies
   pip install -r requirements.txt --force-reinstall
   ```

4. **Frontend Build Issues**
   ```bash
   # Clear Next.js cache
   rm -rf frontend/.next
   
   # Reinstall node modules
   cd frontend
   rm -rf node_modules
   npm install
   ```

### Debug Mode

Enable debug mode for development:

```bash
# Backend
export DEBUG=True
export LOG_LEVEL=DEBUG

# Frontend
export NODE_ENV=development
```

## 📈 Scaling Considerations

### Horizontal Scaling

1. **Load Balancing**
   - Use multiple backend instances
   - Implement session affinity

2. **Database Scaling**
   - Move from SQLite to PostgreSQL
   - Implement database clustering

3. **Caching**
   - Use Redis for session storage
   - Implement response caching

### Performance Optimization

1. **Backend Optimization**
   - Use async/await patterns
   - Implement connection pooling
   - Add response compression

2. **Frontend Optimization**
   - Implement code splitting
   - Use CDN for static assets
   - Optimize bundle size

## 🔄 CI/CD Pipeline

The project includes GitHub Actions for automated deployment:

1. **Tests**: Run on every push/PR
2. **Build**: Create Docker images
3. **Deploy**: Automatically deploy to hosting platforms

### Manual Deployment

```bash
# Build and test
python test_setup.py

# Deploy backend
cd backend
python main.py

# Deploy frontend
cd frontend
npm run build
npm start
```

## 📞 Support

For deployment issues:

1. **Check Logs**: Review application and system logs
2. **Health Checks**: Use built-in health endpoints
3. **Documentation**: Refer to API documentation at `/docs`
4. **Issues**: Create GitHub issues for bugs

## 🎯 Next Steps

After successful deployment:

1. **Monitor Performance**: Use analytics dashboard
2. **Configure Agents**: Customize agent behaviors
3. **Integrate APIs**: Connect to external services
4. **Scale Up**: Add more agents and capabilities

---

**Built with ❤️ by [Harison Viju](https://github.com/Harison-Viju)**

*Demonstrating the future of AI agent architecture with MCP and A2A protocols*
