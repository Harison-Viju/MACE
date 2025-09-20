import React, { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import { 
  CpuChipIcon, 
  CheckCircleIcon, 
  ExclamationTriangleIcon,
  XCircleIcon,
  ClockIcon,
  EyeIcon,
  ArrowPathIcon
} from '@heroicons/react/24/outline';
import toast from 'react-hot-toast';

interface AgentCapability {
  name: string;
  description: string;
  parameters: Record<string, any>;
}

interface Agent {
  agent_id: string;
  agent_type: string;
  status: 'idle' | 'busy' | 'offline' | 'error';
  capabilities: string[];
  last_heartbeat: string;
  current_task?: string;
  tasks_completed: number;
}

interface AgentDetails extends Agent {
  detailed_capabilities: AgentCapability[];
}

const AgentStatus: React.FC = () => {
  const [agents, setAgents] = useState<Agent[]>([]);
  const [selectedAgent, setSelectedAgent] = useState<AgentDetails | null>(null);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);

  useEffect(() => {
    fetchAgents();
    // Set up auto-refresh every 30 seconds
    const interval = setInterval(fetchAgents, 30000);
    return () => clearInterval(interval);
  }, []);

  const fetchAgents = async () => {
    try {
      const response = await fetch('/api/agents');
      if (!response.ok) {
        throw new Error('Failed to fetch agents');
      }
      const data = await response.json();
      setAgents(data);
    } catch (error) {
      console.error('Error fetching agents:', error);
      toast.error('Failed to fetch agent status');
    } finally {
      setLoading(false);
      setRefreshing(false);
    }
  };

  const fetchAgentDetails = async (agentId: string) => {
    try {
      const [agentResponse, capabilitiesResponse] = await Promise.all([
        fetch(`/api/agents/${agentId}`),
        fetch(`/api/agents/${agentId}/capabilities`)
      ]);

      if (!agentResponse.ok || !capabilitiesResponse.ok) {
        throw new Error('Failed to fetch agent details');
      }

      const agentData = await agentResponse.json();
      const capabilitiesData = await capabilitiesResponse.json();

      setSelectedAgent({
        ...agentData,
        detailed_capabilities: capabilitiesData
      });
    } catch (error) {
      console.error('Error fetching agent details:', error);
      toast.error('Failed to fetch agent details');
    }
  };

  const handleRefresh = () => {
    setRefreshing(true);
    fetchAgents();
  };

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'idle':
        return <CheckCircleIcon className="w-5 h-5 text-success-500" />;
      case 'busy':
        return <ClockIcon className="w-5 h-5 text-warning-500" />;
      case 'offline':
        return <XCircleIcon className="w-5 h-5 text-gray-400" />;
      case 'error':
        return <ExclamationTriangleIcon className="w-5 h-5 text-error-500" />;
      default:
        return <CpuChipIcon className="w-5 h-5 text-gray-400" />;
    }
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'idle':
        return 'bg-success-100 text-success-800';
      case 'busy':
        return 'bg-warning-100 text-warning-800';
      case 'offline':
        return 'bg-gray-100 text-gray-800';
      case 'error':
        return 'bg-error-100 text-error-800';
      default:
        return 'bg-gray-100 text-gray-800';
    }
  };

  const formatLastHeartbeat = (timestamp: string) => {
    const date = new Date(timestamp);
    const now = new Date();
    const diffMs = now.getTime() - date.getTime();
    const diffMins = Math.floor(diffMs / 60000);
    
    if (diffMins < 1) return 'Just now';
    if (diffMins < 60) return `${diffMins}m ago`;
    const diffHours = Math.floor(diffMins / 60);
    if (diffHours < 24) return `${diffHours}h ago`;
    return date.toLocaleDateString();
  };

  if (loading) {
    return (
      <div className="flex justify-center items-center h-64">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600"></div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex justify-between items-center">
        <div>
          <h2 className="text-2xl font-bold text-gray-900">Agent Status</h2>
          <p className="text-gray-600">Monitor and manage your AI agents</p>
        </div>
        <button
          onClick={handleRefresh}
          disabled={refreshing}
          className="flex items-center space-x-2 px-4 py-2 bg-primary-600 text-white rounded-lg hover:bg-primary-700 disabled:opacity-50 transition-colors"
        >
          <ArrowPathIcon className={`w-4 h-4 ${refreshing ? 'animate-spin' : ''}`} />
          <span>Refresh</span>
        </button>
      </div>

      {/* Summary Stats */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <div className="bg-white p-6 rounded-lg shadow">
          <div className="flex items-center">
            <div className="p-2 bg-primary-100 rounded-lg">
              <CpuChipIcon className="w-6 h-6 text-primary-600" />
            </div>
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-600">Total Agents</p>
              <p className="text-2xl font-bold text-gray-900">{agents.length}</p>
            </div>
          </div>
        </div>

        <div className="bg-white p-6 rounded-lg shadow">
          <div className="flex items-center">
            <div className="p-2 bg-success-100 rounded-lg">
              <CheckCircleIcon className="w-6 h-6 text-success-600" />
            </div>
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-600">Active</p>
              <p className="text-2xl font-bold text-gray-900">
                {agents.filter(a => a.status === 'idle').length}
              </p>
            </div>
          </div>
        </div>

        <div className="bg-white p-6 rounded-lg shadow">
          <div className="flex items-center">
            <div className="p-2 bg-warning-100 rounded-lg">
              <ClockIcon className="w-6 h-6 text-warning-600" />
            </div>
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-600">Busy</p>
              <p className="text-2xl font-bold text-gray-900">
                {agents.filter(a => a.status === 'busy').length}
              </p>
            </div>
          </div>
        </div>

        <div className="bg-white p-6 rounded-lg shadow">
          <div className="flex items-center">
            <div className="p-2 bg-gray-100 rounded-lg">
              <XCircleIcon className="w-6 h-6 text-gray-600" />
            </div>
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-600">Offline</p>
              <p className="text-2xl font-bold text-gray-900">
                {agents.filter(a => a.status === 'offline').length}
              </p>
            </div>
          </div>
        </div>
      </div>

      {/* Agents Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {agents.map((agent) => (
          <motion.div
            key={agent.agent_id}
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.3 }}
            className="bg-white rounded-lg shadow hover:shadow-lg transition-shadow cursor-pointer"
            onClick={() => fetchAgentDetails(agent.agent_id)}
          >
            <div className="p-6">
              <div className="flex items-center justify-between mb-4">
                <div className="flex items-center space-x-3">
                  {getStatusIcon(agent.status)}
                  <div>
                    <h3 className="text-lg font-semibold text-gray-900">
                      {agent.agent_id}
                    </h3>
                    <p className="text-sm text-gray-600">{agent.agent_type}</p>
                  </div>
                </div>
                <span className={`px-2 py-1 rounded-full text-xs font-medium ${getStatusColor(agent.status)}`}>
                  {agent.status}
                </span>
              </div>

              <div className="space-y-2">
                <div className="flex justify-between text-sm">
                  <span className="text-gray-600">Tasks Completed:</span>
                  <span className="font-medium">{agent.tasks_completed}</span>
                </div>
                <div className="flex justify-between text-sm">
                  <span className="text-gray-600">Capabilities:</span>
                  <span className="font-medium">{agent.capabilities.length}</span>
                </div>
                <div className="flex justify-between text-sm">
                  <span className="text-gray-600">Last Heartbeat:</span>
                  <span className="font-medium">{formatLastHeartbeat(agent.last_heartbeat)}</span>
                </div>
                {agent.current_task && (
                  <div className="flex justify-between text-sm">
                    <span className="text-gray-600">Current Task:</span>
                    <span className="font-medium text-warning-600">Active</span>
                  </div>
                )}
              </div>

              <div className="mt-4">
                <button className="flex items-center space-x-2 text-primary-600 hover:text-primary-700 text-sm font-medium">
                  <EyeIcon className="w-4 h-4" />
                  <span>View Details</span>
                </button>
              </div>
            </div>
          </motion.div>
        ))}
      </div>

      {/* Agent Details Modal */}
      {selectedAgent && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center p-4 z-50">
          <motion.div
            initial={{ opacity: 0, scale: 0.95 }}
            animate={{ opacity: 1, scale: 1 }}
            exit={{ opacity: 0, scale: 0.95 }}
            className="bg-white rounded-lg max-w-2xl w-full max-h-[80vh] overflow-y-auto"
          >
            <div className="p-6">
              <div className="flex justify-between items-center mb-6">
                <h3 className="text-xl font-bold text-gray-900">
                  Agent Details: {selectedAgent.agent_id}
                </h3>
                <button
                  onClick={() => setSelectedAgent(null)}
                  className="text-gray-400 hover:text-gray-600"
                >
                  <XCircleIcon className="w-6 h-6" />
                </button>
              </div>

              <div className="space-y-6">
                {/* Basic Info */}
                <div>
                  <h4 className="text-lg font-semibold text-gray-900 mb-3">Basic Information</h4>
                  <div className="grid grid-cols-2 gap-4">
                    <div>
                      <label className="text-sm font-medium text-gray-600">Agent Type</label>
                      <p className="text-gray-900">{selectedAgent.agent_type}</p>
                    </div>
                    <div>
                      <label className="text-sm font-medium text-gray-600">Status</label>
                      <div className="flex items-center space-x-2">
                        {getStatusIcon(selectedAgent.status)}
                        <span className={`px-2 py-1 rounded-full text-xs font-medium ${getStatusColor(selectedAgent.status)}`}>
                          {selectedAgent.status}
                        </span>
                      </div>
                    </div>
                    <div>
                      <label className="text-sm font-medium text-gray-600">Tasks Completed</label>
                      <p className="text-gray-900">{selectedAgent.tasks_completed}</p>
                    </div>
                    <div>
                      <label className="text-sm font-medium text-gray-600">Last Heartbeat</label>
                      <p className="text-gray-900">{formatLastHeartbeat(selectedAgent.last_heartbeat)}</p>
                    </div>
                  </div>
                </div>

                {/* Capabilities */}
                <div>
                  <h4 className="text-lg font-semibold text-gray-900 mb-3">Capabilities</h4>
                  <div className="space-y-3">
                    {selectedAgent.detailed_capabilities.map((capability, index) => (
                      <div key={index} className="border border-gray-200 rounded-lg p-4">
                        <h5 className="font-medium text-gray-900">{capability.name}</h5>
                        <p className="text-sm text-gray-600 mt-1">{capability.description}</p>
                        {capability.parameters && Object.keys(capability.parameters).length > 0 && (
                          <div className="mt-2">
                            <p className="text-xs font-medium text-gray-500">Parameters:</p>
                            <pre className="text-xs text-gray-600 mt-1 bg-gray-50 p-2 rounded">
                              {JSON.stringify(capability.parameters, null, 2)}
                            </pre>
                          </div>
                        )}
                      </div>
                    ))}
                  </div>
                </div>
              </div>
            </div>
          </motion.div>
        </div>
      )}
    </div>
  );
};

export default AgentStatus;
