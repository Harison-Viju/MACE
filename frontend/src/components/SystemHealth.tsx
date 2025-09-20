import React, { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import { 
  CheckCircleIcon, 
  ExclamationTriangleIcon,
  XCircleIcon,
  ClockIcon,
  ArrowPathIcon,
  EyeIcon
} from '@heroicons/react/24/outline';
import toast from 'react-hot-toast';

interface ComponentStatus {
  name: string;
  status: 'healthy' | 'unhealthy' | 'down';
  message: string;
  last_check: string;
  details?: Record<string, any>;
}

interface HealthData {
  overall_status: string;
  timestamp: string;
  components: Record<string, ComponentStatus>;
  system_metrics: {
    cpu_usage: number;
    memory_usage: number;
    disk_usage: number;
    network_io: string;
    active_connections: number;
  };
  agents: Array<{
    id: string;
    status: string;
    capabilities: string[];
    last_heartbeat: string;
  }>;
  recommendations: string[];
}

const SystemHealth: React.FC = () => {
  const [healthData, setHealthData] = useState<HealthData | null>(null);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [selectedComponent, setSelectedComponent] = useState<string | null>(null);

  useEffect(() => {
    fetchHealthData();
    // Set up auto-refresh every 30 seconds
    const interval = setInterval(fetchHealthData, 30000);
    return () => clearInterval(interval);
  }, []);

  const fetchHealthData = async () => {
    try {
      const response = await fetch('/api/health/detailed');
      if (!response.ok) {
        throw new Error('Failed to fetch health data');
      }
      const data = await response.json();
      setHealthData(data);
    } catch (error) {
      console.error('Error fetching health data:', error);
      toast.error('Failed to fetch system health data');
    } finally {
      setLoading(false);
      setRefreshing(false);
    }
  };

  const handleRefresh = () => {
    setRefreshing(true);
    fetchHealthData();
  };

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'healthy':
        return <CheckCircleIcon className="w-5 h-5 text-success-500" />;
      case 'unhealthy':
        return <ExclamationTriangleIcon className="w-5 h-5 text-warning-500" />;
      case 'down':
        return <XCircleIcon className="w-5 h-5 text-error-500" />;
      default:
        return <ClockIcon className="w-5 h-5 text-gray-400" />;
    }
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'healthy':
        return 'bg-success-100 text-success-800 border-success-200';
      case 'unhealthy':
        return 'bg-warning-100 text-warning-800 border-warning-200';
      case 'down':
        return 'bg-error-100 text-error-800 border-error-200';
      default:
        return 'bg-gray-100 text-gray-800 border-gray-200';
    }
  };

  const getOverallStatusColor = (status: string) => {
    switch (status) {
      case 'healthy':
        return 'text-success-600';
      case 'degraded':
        return 'text-warning-600';
      case 'unhealthy':
        return 'text-error-600';
      default:
        return 'text-gray-600';
    }
  };

  const formatLastCheck = (timestamp: string) => {
    const date = new Date(timestamp);
    return date.toLocaleString();
  };

  const getUsageColor = (usage: number) => {
    if (usage < 50) return 'text-success-600';
    if (usage < 80) return 'text-warning-600';
    return 'text-error-600';
  };

  if (loading) {
    return (
      <div className="flex justify-center items-center h-64">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600"></div>
      </div>
    );
  }

  if (!healthData) {
    return (
      <div className="text-center py-12">
        <XCircleIcon className="w-12 h-12 text-gray-400 mx-auto mb-4" />
        <p className="text-gray-600">No health data available</p>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex justify-between items-center">
        <div>
          <h2 className="text-2xl font-bold text-gray-900">System Health</h2>
          <p className="text-gray-600">Monitor system components and performance</p>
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

      {/* Overall Status */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        className="bg-white p-6 rounded-lg shadow"
      >
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-4">
            {getStatusIcon(healthData.overall_status)}
            <div>
              <h3 className="text-lg font-semibold text-gray-900">Overall System Status</h3>
              <p className={`text-sm font-medium ${getOverallStatusColor(healthData.overall_status)}`}>
                {healthData.overall_status.charAt(0).toUpperCase() + healthData.overall_status.slice(1)}
              </p>
            </div>
          </div>
          <div className="text-sm text-gray-500">
            Last updated: {formatLastCheck(healthData.timestamp)}
          </div>
        </div>
      </motion.div>

      {/* System Metrics */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.3, delay: 0.1 }}
        className="bg-white p-6 rounded-lg shadow"
      >
        <h3 className="text-lg font-semibold text-gray-900 mb-4">System Metrics</h3>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-5 gap-4">
          <div className="text-center">
            <div className={`text-2xl font-bold ${getUsageColor(healthData.system_metrics.cpu_usage)}`}>
              {healthData.system_metrics.cpu_usage}%
            </div>
            <div className="text-sm text-gray-600">CPU Usage</div>
          </div>
          <div className="text-center">
            <div className={`text-2xl font-bold ${getUsageColor(healthData.system_metrics.memory_usage)}`}>
              {healthData.system_metrics.memory_usage}%
            </div>
            <div className="text-sm text-gray-600">Memory Usage</div>
          </div>
          <div className="text-center">
            <div className={`text-2xl font-bold ${getUsageColor(healthData.system_metrics.disk_usage)}`}>
              {healthData.system_metrics.disk_usage}%
            </div>
            <div className="text-sm text-gray-600">Disk Usage</div>
          </div>
          <div className="text-center">
            <div className="text-2xl font-bold text-gray-900">
              {healthData.system_metrics.active_connections}
            </div>
            <div className="text-sm text-gray-600">Active Connections</div>
          </div>
          <div className="text-center">
            <div className="text-2xl font-bold text-success-600">
              {healthData.system_metrics.network_io}
            </div>
            <div className="text-sm text-gray-600">Network I/O</div>
          </div>
        </div>
      </motion.div>

      {/* Components Status */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.3, delay: 0.2 }}
        className="bg-white p-6 rounded-lg shadow"
      >
        <h3 className="text-lg font-semibold text-gray-900 mb-4">Component Status</h3>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {Object.entries(healthData.components).map(([name, component]) => (
            <motion.div
              key={name}
              initial={{ opacity: 0, scale: 0.95 }}
              animate={{ opacity: 1, scale: 1 }}
              transition={{ duration: 0.3 }}
              className={`border rounded-lg p-4 cursor-pointer hover:shadow-md transition-shadow ${getStatusColor(component.status)}`}
              onClick={() => setSelectedComponent(name)}
            >
              <div className="flex items-center justify-between mb-2">
                <h4 className="font-medium capitalize">{name.replace('_', ' ')}</h4>
                {getStatusIcon(component.status)}
              </div>
              <p className="text-sm mb-2">{component.message}</p>
              <div className="flex items-center justify-between text-xs text-gray-500">
                <span>Last check: {formatLastCheck(component.last_check)}</span>
                <EyeIcon className="w-4 h-4" />
              </div>
            </motion.div>
          ))}
        </div>
      </motion.div>

      {/* Agents Status */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.3, delay: 0.3 }}
        className="bg-white p-6 rounded-lg shadow"
      >
        <h3 className="text-lg font-semibold text-gray-900 mb-4">Agent Status</h3>
        <div className="overflow-x-auto">
          <table className="min-w-full divide-y divide-gray-200">
            <thead className="bg-gray-50">
              <tr>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Agent ID
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Status
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Capabilities
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Last Heartbeat
                </th>
              </tr>
            </thead>
            <tbody className="bg-white divide-y divide-gray-200">
              {healthData.agents.map((agent) => (
                <tr key={agent.id}>
                  <td className="px-6 py-4 whitespace-nowrap text-sm font-medium text-gray-900">
                    {agent.id}
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap">
                    <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${getStatusColor(agent.status)}`}>
                      {agent.status}
                    </span>
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                    {agent.capabilities.length} capabilities
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                    {formatLastCheck(agent.last_heartbeat)}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </motion.div>

      {/* Recommendations */}
      {healthData.recommendations.length > 0 && (
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.3, delay: 0.4 }}
          className="bg-white p-6 rounded-lg shadow"
        >
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Recommendations</h3>
          <div className="space-y-2">
            {healthData.recommendations.map((recommendation, index) => (
              <div key={index} className="flex items-start space-x-3">
                <ExclamationTriangleIcon className="w-5 h-5 text-warning-500 mt-0.5" />
                <p className="text-sm text-gray-700">{recommendation}</p>
              </div>
            ))}
          </div>
        </motion.div>
      )}

      {/* Component Details Modal */}
      {selectedComponent && healthData.components[selectedComponent] && (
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
                  Component Details: {selectedComponent.replace('_', ' ')}
                </h3>
                <button
                  onClick={() => setSelectedComponent(null)}
                  className="text-gray-400 hover:text-gray-600"
                >
                  <XCircleIcon className="w-6 h-6" />
                </button>
              </div>

              <div className="space-y-4">
                <div>
                  <label className="text-sm font-medium text-gray-600">Status</label>
                  <div className="flex items-center space-x-2 mt-1">
                    {getStatusIcon(healthData.components[selectedComponent].status)}
                    <span className={`px-2 py-1 rounded-full text-xs font-medium ${getStatusColor(healthData.components[selectedComponent].status)}`}>
                      {healthData.components[selectedComponent].status}
                    </span>
                  </div>
                </div>

                <div>
                  <label className="text-sm font-medium text-gray-600">Message</label>
                  <p className="text-gray-900 mt-1">{healthData.components[selectedComponent].message}</p>
                </div>

                <div>
                  <label className="text-sm font-medium text-gray-600">Last Check</label>
                  <p className="text-gray-900 mt-1">{formatLastCheck(healthData.components[selectedComponent].last_check)}</p>
                </div>

                {healthData.components[selectedComponent].details && (
                  <div>
                    <label className="text-sm font-medium text-gray-600">Details</label>
                    <pre className="text-sm text-gray-600 mt-1 bg-gray-50 p-3 rounded overflow-x-auto">
                      {JSON.stringify(healthData.components[selectedComponent].details, null, 2)}
                    </pre>
                  </div>
                )}
              </div>
            </div>
          </motion.div>
        </div>
      )}
    </div>
  );
};

export default SystemHealth;
