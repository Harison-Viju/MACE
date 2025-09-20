import React, { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import { 
  ChartBarIcon, 
  ClockIcon, 
  CheckCircleIcon,
  ExclamationTriangleIcon,
  ArrowTrendingUpIcon,
  ArrowTrendingDownIcon
} from '@heroicons/react/24/outline';
import { Line, Bar, Doughnut } from 'react-chartjs-2';
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  BarElement,
  Title,
  Tooltip,
  Legend,
  ArcElement,
} from 'chart.js';
import toast from 'react-hot-toast';

// Register Chart.js components
ChartJS.register(
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  BarElement,
  Title,
  Tooltip,
  Legend,
  ArcElement
);

interface AnalyticsData {
  metrics: Array<{
    metric_name: string;
    value: number;
    unit: string;
    timestamp: string;
  }>;
  performance: {
    period: string;
    total_requests: number;
    average_response_time: number;
    success_rate: number;
    agent_utilization: Record<string, number>;
    intent_distribution: Record<string, number>;
    customer_satisfaction: number;
  };
  intents: {
    intent_distribution: Record<string, number>;
    intent_percentages: Record<string, number>;
    total_intents: number;
    unique_intents: number;
    top_intents: Array<[string, number]>;
  };
  agent_performance: {
    agent_performance: Record<string, any>;
    summary: {
      total_agents: number;
      active_agents: number;
      average_tasks_per_agent: number;
    };
  };
}

const AnalyticsDashboard: React.FC = () => {
  const [data, setData] = useState<AnalyticsData | null>(null);
  const [loading, setLoading] = useState(true);
  const [timeRange, setTimeRange] = useState('24h');

  useEffect(() => {
    fetchAnalytics();
    // Set up auto-refresh every 60 seconds
    const interval = setInterval(fetchAnalytics, 60000);
    return () => clearInterval(interval);
  }, [timeRange]);

  const fetchAnalytics = async () => {
    try {
      const [metricsResponse, performanceResponse, intentsResponse, agentResponse] = await Promise.all([
        fetch('/api/analytics/metrics'),
        fetch(`/api/analytics/performance?period=${timeRange}`),
        fetch('/api/analytics/intents'),
        fetch('/api/analytics/agents/performance')
      ]);

      if (!metricsResponse.ok || !performanceResponse.ok || !intentsResponse.ok || !agentResponse.ok) {
        throw new Error('Failed to fetch analytics data');
      }

      const [metrics, performance, intents, agentPerformance] = await Promise.all([
        metricsResponse.json(),
        performanceResponse.json(),
        intentsResponse.json(),
        agentResponse.json()
      ]);

      setData({
        metrics,
        performance,
        intents,
        agent_performance: agentPerformance
      });
    } catch (error) {
      console.error('Error fetching analytics:', error);
      toast.error('Failed to fetch analytics data');
    } finally {
      setLoading(false);
    }
  };

  const getMetricIcon = (metricName: string) => {
    switch (metricName) {
      case 'total_customers':
        return <CheckCircleIcon className="w-5 h-5 text-primary-600" />;
      case 'total_tasks':
        return <ChartBarIcon className="w-5 h-5 text-success-600" />;
      case 'average_response_time':
        return <ClockIcon className="w-5 h-5 text-warning-600" />;
      case 'success_rate':
        return <CheckCircleIcon className="w-5 h-5 text-success-600" />;
      default:
        return <ChartBarIcon className="w-5 h-5 text-gray-600" />;
    }
  };

  const formatValue = (value: number, unit: string) => {
    if (unit === 'percentage') {
      return `${value.toFixed(1)}%`;
    } else if (unit === 'seconds') {
      return `${value.toFixed(1)}s`;
    } else if (unit === 'requests_per_minute') {
      return `${value.toFixed(1)}/min`;
    } else {
      return value.toString();
    }
  };

  if (loading) {
    return (
      <div className="flex justify-center items-center h-64">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600"></div>
      </div>
    );
  }

  if (!data) {
    return (
      <div className="text-center py-12">
        <ExclamationTriangleIcon className="w-12 h-12 text-gray-400 mx-auto mb-4" />
        <p className="text-gray-600">No analytics data available</p>
      </div>
    );
  }

  // Prepare chart data
  const intentChartData = {
    labels: Object.keys(data.intents.intent_distribution),
    datasets: [
      {
        data: Object.values(data.intents.intent_distribution),
        backgroundColor: [
          '#3B82F6', '#10B981', '#F59E0B', '#EF4444', '#8B5CF6', '#06B6D4'
        ],
        borderWidth: 0,
      },
    ],
  };

  const agentUtilizationData = {
    labels: Object.keys(data.performance.agent_utilization),
    datasets: [
      {
        label: 'Utilization %',
        data: Object.values(data.performance.agent_utilization),
        backgroundColor: '#3B82F6',
        borderColor: '#2563EB',
        borderWidth: 1,
      },
    ],
  };

  const trendData = {
    labels: ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'],
    datasets: [
      {
        label: 'Requests',
        data: [120, 150, 180, 200, 190, 160, 140],
        borderColor: '#3B82F6',
        backgroundColor: 'rgba(59, 130, 246, 0.1)',
        tension: 0.4,
      },
      {
        label: 'Response Time (s)',
        data: [2.1, 2.3, 2.0, 1.9, 2.2, 2.4, 2.1],
        borderColor: '#10B981',
        backgroundColor: 'rgba(16, 185, 129, 0.1)',
        tension: 0.4,
        yAxisID: 'y1',
      },
    ],
  };

  const chartOptions = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      legend: {
        position: 'top' as const,
      },
    },
    scales: {
      y: {
        beginAtZero: true,
      },
      y1: {
        type: 'linear' as const,
        display: true,
        position: 'right' as const,
        grid: {
          drawOnChartArea: false,
        },
      },
    },
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex justify-between items-center">
        <div>
          <h2 className="text-2xl font-bold text-gray-900">Analytics Dashboard</h2>
          <p className="text-gray-600">Monitor system performance and customer interactions</p>
        </div>
        <div className="flex space-x-2">
          {['1h', '24h', '7d', '30d'].map((range) => (
            <button
              key={range}
              onClick={() => setTimeRange(range)}
              className={`px-3 py-1 rounded-lg text-sm font-medium transition-colors ${
                timeRange === range
                  ? 'bg-primary-600 text-white'
                  : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
              }`}
            >
              {range}
            </button>
          ))}
        </div>
      </div>

      {/* Key Metrics */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        {data.metrics.slice(0, 4).map((metric, index) => (
          <motion.div
            key={metric.metric_name}
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.3, delay: index * 0.1 }}
            className="bg-white p-6 rounded-lg shadow"
          >
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-gray-600 capitalize">
                  {metric.metric_name.replace('_', ' ')}
                </p>
                <p className="text-2xl font-bold text-gray-900">
                  {formatValue(metric.value, metric.unit)}
                </p>
              </div>
              <div className="p-2 bg-gray-100 rounded-lg">
                {getMetricIcon(metric.metric_name)}
              </div>
            </div>
          </motion.div>
        ))}
      </div>

      {/* Charts Row */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Intent Distribution */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.5, delay: 0.2 }}
          className="bg-white p-6 rounded-lg shadow"
        >
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Intent Distribution</h3>
          <div className="h-64">
            <Doughnut data={intentChartData} options={{ responsive: true, maintainAspectRatio: false }} />
          </div>
        </motion.div>

        {/* Agent Utilization */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.5, delay: 0.3 }}
          className="bg-white p-6 rounded-lg shadow"
        >
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Agent Utilization</h3>
          <div className="h-64">
            <Bar data={agentUtilizationData} options={{ responsive: true, maintainAspectRatio: false }} />
          </div>
        </motion.div>
      </div>

      {/* Performance Trends */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5, delay: 0.4 }}
        className="bg-white p-6 rounded-lg shadow"
      >
        <h3 className="text-lg font-semibold text-gray-900 mb-4">Performance Trends</h3>
        <div className="h-64">
          <Line data={trendData} options={chartOptions} />
        </div>
      </motion.div>

      {/* Detailed Stats */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {/* Performance Summary */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.5, delay: 0.5 }}
          className="bg-white p-6 rounded-lg shadow"
        >
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Performance Summary</h3>
          <div className="space-y-4">
            <div className="flex justify-between items-center">
              <span className="text-gray-600">Total Requests</span>
              <span className="font-semibold">{data.performance.total_requests}</span>
            </div>
            <div className="flex justify-between items-center">
              <span className="text-gray-600">Avg Response Time</span>
              <span className="font-semibold">{data.performance.average_response_time}s</span>
            </div>
            <div className="flex justify-between items-center">
              <span className="text-gray-600">Success Rate</span>
              <span className="font-semibold text-success-600">{data.performance.success_rate}%</span>
            </div>
            <div className="flex justify-between items-center">
              <span className="text-gray-600">Customer Satisfaction</span>
              <span className="font-semibold text-primary-600">{data.performance.customer_satisfaction}/5</span>
            </div>
          </div>
        </motion.div>

        {/* Agent Performance */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.5, delay: 0.6 }}
          className="bg-white p-6 rounded-lg shadow"
        >
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Agent Performance</h3>
          <div className="space-y-4">
            <div className="flex justify-between items-center">
              <span className="text-gray-600">Total Agents</span>
              <span className="font-semibold">{data.agent_performance.summary.total_agents}</span>
            </div>
            <div className="flex justify-between items-center">
              <span className="text-gray-600">Active Agents</span>
              <span className="font-semibold text-success-600">{data.agent_performance.summary.active_agents}</span>
            </div>
            <div className="flex justify-between items-center">
              <span className="text-gray-600">Avg Tasks/Agent</span>
              <span className="font-semibold">{data.agent_performance.summary.average_tasks_per_agent.toFixed(1)}</span>
            </div>
            <div className="flex justify-between items-center">
              <span className="text-gray-600">Unique Intents</span>
              <span className="font-semibold">{data.intents.unique_intents}</span>
            </div>
          </div>
        </motion.div>
      </div>

      {/* Top Intents */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5, delay: 0.7 }}
        className="bg-white p-6 rounded-lg shadow"
      >
        <h3 className="text-lg font-semibold text-gray-900 mb-4">Top Intents</h3>
        <div className="space-y-3">
          {data.intents.top_intents.map(([intent, count], index) => (
            <div key={intent} className="flex items-center justify-between">
              <div className="flex items-center space-x-3">
                <span className="text-sm font-medium text-gray-500">#{index + 1}</span>
                <span className="text-gray-900 capitalize">{intent.replace('_', ' ')}</span>
              </div>
              <div className="flex items-center space-x-2">
                <span className="text-sm font-semibold text-gray-900">{count}</span>
                <div className="w-20 bg-gray-200 rounded-full h-2">
                  <div
                    className="bg-primary-600 h-2 rounded-full"
                    style={{ width: `${(count / data.intents.top_intents[0][1]) * 100}%` }}
                  />
                </div>
              </div>
            </div>
          ))}
        </div>
      </motion.div>
    </div>
  );
};

export default AnalyticsDashboard;
