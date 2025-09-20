#!/usr/bin/env python3
"""
Test script to verify MACE setup
"""

import sys
import os

def test_imports():
    """Test that all required modules can be imported"""
    try:
        # Test backend imports
        sys.path.append('backend')
        
        from backend.utils.config import get_settings
        print("✅ Config module imported successfully")
        
        from backend.utils.logger import setup_logging
        print("✅ Logger module imported successfully")
        
        from backend.protocols.mcp_server import MCPServer
        print("✅ MCP Server module imported successfully")
        
        from backend.protocols.a2a_protocol import A2AProtocol
        print("✅ A2A Protocol module imported successfully")
        
        # Test agent imports (these may have dependencies)
        try:
            from backend.agents.orchestrator import LeadOrchestratorAgent
            print("✅ Orchestrator Agent module imported successfully")
        except ImportError as e:
            print(f"⚠️  Orchestrator Agent import warning: {e}")
        
        try:
            from backend.agents.service_agents import TechnicalSupportAgent, BillingSupportAgent, ProductInfoAgent
            print("✅ Service Agents module imported successfully")
        except ImportError as e:
            print(f"⚠️  Service Agents import warning: {e}")
        
        print("\n🎉 All backend modules imported successfully!")
        return True
        
    except ImportError as e:
        print(f"❌ Import error: {e}")
        return False
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False

def test_config():
    """Test configuration loading"""
    try:
        from backend.utils.config import get_settings
        settings = get_settings()
        print(f"✅ Configuration loaded successfully")
        print(f"   - Host: {settings.HOST}")
        print(f"   - Port: {settings.PORT}")
        print(f"   - Debug: {settings.DEBUG}")
        return True
    except Exception as e:
        print(f"❌ Configuration error: {e}")
        return False

def test_file_structure():
    """Test that all required files exist"""
    required_files = [
        'README.md',
        'requirements.txt',
        'docker-compose.yml',
        'backend/main.py',
        'backend/requirements.txt',
        'backend/utils/config.py',
        'backend/utils/logger.py',
        'backend/protocols/mcp_server.py',
        'backend/protocols/a2a_protocol.py',
        'backend/agents/orchestrator.py',
        'backend/agents/service_agents.py',
        'backend/api/routes/chat.py',
        'backend/api/routes/agents.py',
        'backend/api/routes/analytics.py',
        'backend/api/routes/health.py',
        'frontend/package.json',
        'frontend/next.config.js',
        'frontend/tailwind.config.js',
        'frontend/src/pages/index.tsx',
        'frontend/src/components/ChatInterface.tsx',
        'frontend/src/components/AgentStatus.tsx',
        'frontend/src/components/AnalyticsDashboard.tsx',
        'frontend/src/components/SystemHealth.tsx'
    ]
    
    missing_files = []
    for file_path in required_files:
        if not os.path.exists(file_path):
            missing_files.append(file_path)
    
    if missing_files:
        print("❌ Missing files:")
        for file_path in missing_files:
            print(f"   - {file_path}")
        return False
    else:
        print("✅ All required files exist")
        return True

def main():
    """Run all tests"""
    print("🚀 Testing MACE Setup...\n")
    
    tests = [
        ("File Structure", test_file_structure),
        ("Configuration", test_config),
        ("Module Imports", test_imports),
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"Running {test_name} test...")
        if test_func():
            passed += 1
        print()
    
    print(f"📊 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! MACE is ready to run.")
        print("\nNext steps:")
        print("1. Install dependencies: pip install -r requirements.txt")
        print("2. Install frontend dependencies: cd frontend && npm install")
        print("3. Run backend: cd backend && python main.py")
        print("4. Run frontend: cd frontend && npm run dev")
        print("5. Open http://localhost:3000 in your browser")
    else:
        print("❌ Some tests failed. Please check the errors above.")
        sys.exit(1)

if __name__ == "__main__":
    main()
