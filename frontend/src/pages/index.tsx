import React, { useState, useEffect } from 'react';
import Head from 'next/head';
import { motion } from 'framer-motion';
import { 
  ChatBubbleLeftRightIcon, 
  CpuChipIcon, 
  ChartBarIcon,
  CogIcon,
  RocketLaunchIcon,
  CheckCircleIcon
} from '@heroicons/react/24/outline';
import ChatInterface from '../components/ChatInterface';
import AgentStatus from '../components/AgentStatus';
import AnalyticsDashboard from '../components/AnalyticsDashboard';
import SystemHealth from '../components/SystemHealth';

const MACE_DASHBOARD = () => {
  const [activeTab, setActiveTab] = useState('chat');
  const [systemStatus, setSystemStatus] = useState<any>(null);

  useEffect(() => {
    // Fetch system status on component mount
    fetchSystemStatus();
  }, []);

  const fetchSystemStatus = async () => {
    try {
      const response = await fetch('/api/status');
      const data = await response.json();
      setSystemStatus(data);
    } catch (error) {
      console.error('Error fetching system status:', error);
    }
  };

  const tabs = [
    { id: 'chat', name: 'Chat Interface', icon: ChatBubbleLeftRightIcon },
    { id: 'agents', name: 'Agent Status', icon: CpuChipIcon },
    { id: 'analytics', name: 'Analytics', icon: ChartBarIcon },
    { id: 'health', name: 'System Health', icon: CogIcon },
  ];

  const features = [
    {
      name: 'Multi-Agent Architecture',
      description: 'Intelligent agents working together to provide comprehensive customer support',
      icon: CpuChipIcon,
    },
    {
      name: 'MCP Protocol Integration',
      description: 'Model Context Protocol for seamless tool integration and resource management',
      icon: CogIcon,
    },
    {
      name: 'A2A Communication',
      description: 'Agent-to-Agent protocol enabling sophisticated inter-agent coordination',
      icon: RocketLaunchIcon,
    },
    {
      name: 'Real-time Analytics',
      description: 'Live performance metrics and insights for continuous optimization',
      icon: ChartBarIcon,
    },
  ];

  return (
    <>
      <Head>
        <title>MACE - Multi-Agent Customer Experience Orchestrator</title>
        <meta name="description" content="Intelligent customer service ecosystem using multiple AI agents" />
        <meta name="viewport" content="width=device-width, initial-scale=1" />
        <link rel="icon" href="/favicon.ico" />
      </Head>

      <div className="min-h-screen bg-gradient-to-br from-primary-50 to-secondary-50">
        {/* Header */}
        <header className="bg-white shadow-sm border-b border-gray-200">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <div className="flex justify-between items-center py-6">
              <div className="flex items-center">
                <div className="flex-shrink-0">
                  <h1 className="text-3xl font-bold text-primary-600">
                    🚀 MACE
                  </h1>
                </div>
                <div className="ml-4">
                  <p className="text-sm text-gray-600">
                    Multi-Agent Customer Experience Orchestrator
                  </p>
                </div>
              </div>
              
              {systemStatus && (
                <div className="flex items-center space-x-4">
                  <div className="flex items-center">
                    <div className={`w-3 h-3 rounded-full mr-2 ${
                      systemStatus.status === 'running' ? 'bg-success-500' : 'bg-error-500'
                    }`} />
                    <span className="text-sm font-medium text-gray-700">
                      System {systemStatus.status}
                    </span>
                  </div>
                  <div className="text-sm text-gray-500">
                    {systemStatus.agents_active} agents active
                  </div>
                </div>
              )}
            </div>
          </div>
        </header>

        {/* Navigation Tabs */}
        <nav className="bg-white border-b border-gray-200">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <div className="flex space-x-8">
              {tabs.map((tab) => (
                <button
                  key={tab.id}
                  onClick={() => setActiveTab(tab.id)}
                  className={`flex items-center py-4 px-1 border-b-2 font-medium text-sm ${
                    activeTab === tab.id
                      ? 'border-primary-500 text-primary-600'
                      : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
                  }`}
                >
                  <tab.icon className="w-5 h-5 mr-2" />
                  {tab.name}
                </button>
              ))}
            </div>
          </div>
        </nav>

        {/* Main Content */}
        <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
          {activeTab === 'chat' && (
            <motion.div
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.5 }}
            >
              <ChatInterface />
            </motion.div>
          )}

          {activeTab === 'agents' && (
            <motion.div
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.5 }}
            >
              <AgentStatus />
            </motion.div>
          )}

          {activeTab === 'analytics' && (
            <motion.div
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.5 }}
            >
              <AnalyticsDashboard />
            </motion.div>
          )}

          {activeTab === 'health' && (
            <motion.div
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.5 }}
            >
              <SystemHealth />
            </motion.div>
          )}
        </main>

        {/* Features Section */}
        <section className="bg-white py-16">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <div className="text-center">
              <h2 className="text-3xl font-bold text-gray-900 mb-4">
                Powered by Advanced AI Technology
              </h2>
              <p className="text-lg text-gray-600 mb-12">
                MACE leverages cutting-edge protocols and multi-agent architecture to deliver 
                intelligent customer service automation.
              </p>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-8">
              {features.map((feature, index) => (
                <motion.div
                  key={feature.name}
                  initial={{ opacity: 0, y: 20 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ duration: 0.5, delay: index * 0.1 }}
                  className="text-center"
                >
                  <div className="bg-primary-100 rounded-full w-16 h-16 flex items-center justify-center mx-auto mb-4">
                    <feature.icon className="w-8 h-8 text-primary-600" />
                  </div>
                  <h3 className="text-lg font-semibold text-gray-900 mb-2">
                    {feature.name}
                  </h3>
                  <p className="text-gray-600">
                    {feature.description}
                  </p>
                </motion.div>
              ))}
            </div>
          </div>
        </section>

        {/* Footer */}
        <footer className="bg-gray-900 text-white py-8">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <div className="flex justify-between items-center">
              <div>
                <h3 className="text-lg font-semibold">MACE</h3>
                <p className="text-gray-400">
                  Multi-Agent Customer Experience Orchestrator
                </p>
              </div>
              <div className="flex items-center space-x-4">
                <CheckCircleIcon className="w-5 h-5 text-success-500" />
                <span className="text-sm text-gray-400">
                  Built with ❤️ by Harison Viju
                </span>
              </div>
            </div>
          </div>
        </footer>
      </div>
    </>
  );
};

export default MACE_DASHBOARD;
