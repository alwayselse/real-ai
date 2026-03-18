import React, { useEffect, useState } from 'react';
import { X, TrendingUp, Activity, Zap } from 'lucide-react';
import { analyticsAPI } from '../services/api';

interface AnalyticsModalProps {
  onClose: () => void;
}

const AnalyticsModal: React.FC<AnalyticsModalProps> = ({ onClose }) => {
  const [overview, setOverview] = useState<any>(null);
  const [trends, setTrends] = useState<any[]>([]);
  const [modelComparison, setModelComparison] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [timeRange, setTimeRange] = useState(7);

  useEffect(() => {
    loadAnalytics();
  }, [timeRange]);

  const loadAnalytics = async () => {
    try {
      setLoading(true);
      const [overviewData, trendsData, modelsData] = await Promise.all([
        analyticsAPI.getOverviewStats(timeRange),
        analyticsAPI.getTrends(timeRange),
        analyticsAPI.getModelComparison(timeRange),
      ]);
      setOverview(overviewData);
      setTrends(trendsData.trends || []);
      setModelComparison(modelsData.models || []);
    } catch (error) {
      console.error('Failed to load analytics:', error);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="fixed inset-0 bg-black bg-opacity-70 flex items-center justify-center z-50 p-4">
      <div className="bg-dark-200 rounded-lg w-full max-w-6xl max-h-[90vh] flex flex-col border border-gray-700">
        {/* Header */}
        <div className="flex items-center justify-between p-6 border-b border-gray-700">
          <div>
            <h2 className="text-2xl font-semibold text-white">Analytics Dashboard</h2>
            <p className="text-sm text-gray-400 mt-1">
              Insights and trends from your AI interactions
            </p>
          </div>
          <button
            onClick={onClose}
            className="p-2 text-gray-400 hover:text-white transition-colors"
          >
            <X size={24} />
          </button>
        </div>

        {/* Time Range Selector */}
        <div className="p-6 border-b border-gray-700 flex items-center gap-3">
          <span className="text-sm text-gray-400">Time Range:</span>
          {[7, 30, 90].map((days) => (
            <button
              key={days}
              onClick={() => setTimeRange(days)}
              className={`px-4 py-2 rounded-lg text-sm transition-colors ${
                timeRange === days
                  ? 'bg-primary text-white'
                  : 'bg-dark-300 text-gray-400 hover:bg-dark-100'
              }`}
            >
              {days} days
            </button>
          ))}
        </div>

        {/* Content */}
        <div className="flex-1 overflow-y-auto p-6">
          {loading ? (
            <div className="flex items-center justify-center h-64">
              <div className="text-gray-400">Loading analytics...</div>
            </div>
          ) : (
            <div className="space-y-6">
              {/* Overview Stats */}
              {overview && (
                <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                  <div className="bg-dark-300 rounded-lg p-5 border border-gray-700">
                    <div className="flex items-center gap-3 mb-2">
                      <div className="p-2 bg-blue-900 bg-opacity-30 rounded-lg">
                        <Activity size={20} className="text-blue-400" />
                      </div>
                      <span className="text-sm text-gray-400">Total Conversations</span>
                    </div>
                    <div className="text-3xl font-bold text-white">
                      {overview.total_conversations}
                    </div>
                  </div>

                  <div className="bg-dark-300 rounded-lg p-5 border border-gray-700">
                    <div className="flex items-center gap-3 mb-2">
                      <div className="p-2 bg-green-900 bg-opacity-30 rounded-lg">
                        <TrendingUp size={20} className="text-green-400" />
                      </div>
                      <span className="text-sm text-gray-400">Avg Confidence</span>
                    </div>
                    <div className="text-3xl font-bold text-white">
                      {(overview.avg_confidence * 100).toFixed(0)}%
                    </div>
                  </div>

                  <div className="bg-dark-300 rounded-lg p-5 border border-gray-700">
                    <div className="flex items-center gap-3 mb-2">
                      <div className="p-2 bg-amber-900 bg-opacity-30 rounded-lg">
                        <Zap size={20} className="text-amber-400" />
                      </div>
                      <span className="text-sm text-gray-400">Total Signals</span>
                    </div>
                    <div className="text-3xl font-bold text-white">
                      {overview.total_signals}
                    </div>
                  </div>
                </div>
              )}

              {/* Model Comparison */}
              {modelComparison.length > 0 && (
                <div className="bg-dark-300 rounded-lg p-5 border border-gray-700">
                  <h3 className="text-lg font-semibold text-white mb-4">Model Performance</h3>
                  <div className="space-y-3">
                    {modelComparison.map((model, idx) => (
                      <div key={idx} className="flex items-center gap-4">
                        <div className="w-32 text-sm text-gray-300 truncate">
                          {model.model_id}
                        </div>
                        <div className="flex-1">
                          <div className="flex items-center gap-2">
                            <div className="flex-1 bg-dark-100 rounded-full h-2 overflow-hidden">
                              <div
                                className="h-full bg-primary rounded-full"
                                style={{ width: `${model.avg_confidence * 100}%` }}
                              />
                            </div>
                            <span className="text-sm text-gray-400 w-12 text-right">
                              {(model.avg_confidence * 100).toFixed(0)}%
                            </span>
                          </div>
                        </div>
                        <div className="text-sm text-gray-500">
                          {model.usage_count} uses
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {/* Confidence Trend */}
              {trends.length > 0 && (
                <div className="bg-dark-300 rounded-lg p-5 border border-gray-700">
                  <h3 className="text-lg font-semibold text-white mb-4">Confidence Trend</h3>
                  <div className="h-64 flex items-end gap-2">
                    {trends.slice(-14).map((trend, idx) => (
                      <div key={idx} className="flex-1 flex flex-col items-center gap-2">
                        <div className="flex-1 w-full flex items-end">
                          <div
                            className="w-full bg-primary rounded-t"
                            style={{
                              height: `${trend.avg_confidence * 100}%`,
                            }}
                          />
                        </div>
                        <div className="text-xs text-gray-500 rotate-45 origin-left">
                          {new Date(trend.date).toLocaleDateString('en-US', {
                            month: 'short',
                            day: 'numeric',
                          })}
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {/* Additional Metrics */}
              {overview && (
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  <div className="bg-dark-300 rounded-lg p-5 border border-gray-700">
                    <h4 className="text-sm font-semibold text-gray-400 uppercase mb-3">
                      Detection Metrics
                    </h4>
                    <div className="space-y-2">
                      <div className="flex justify-between text-sm">
                        <span className="text-gray-400">Overconfidence Detected</span>
                        <span className="text-white font-medium">
                          {overview.overconfidence_rate 
                            ? (overview.overconfidence_rate * 100).toFixed(1)
                            : 0}%
                        </span>
                      </div>
                      <div className="flex justify-between text-sm">
                        <span className="text-gray-400">Memory Grounded</span>
                        <span className="text-white font-medium">
                          {overview.memory_grounding_rate
                            ? (overview.memory_grounding_rate * 100).toFixed(1)
                            : 0}%
                        </span>
                      </div>
                      <div className="flex justify-between text-sm">
                        <span className="text-gray-400">Probes Usage</span>
                        <span className="text-white font-medium">
                          {overview.probes_usage_rate
                            ? (overview.probes_usage_rate * 100).toFixed(1)
                            : 0}%
                        </span>
                      </div>
                    </div>
                  </div>

                  <div className="bg-dark-300 rounded-lg p-5 border border-gray-700">
                    <h4 className="text-sm font-semibold text-gray-400 uppercase mb-3">
                      Performance
                    </h4>
                    <div className="space-y-2">
                      <div className="flex justify-between text-sm">
                        <span className="text-gray-400">Avg Response Time</span>
                        <span className="text-white font-medium">
                          {overview.avg_execution_time_ms
                            ? `${overview.avg_execution_time_ms.toFixed(0)}ms`
                            : 'N/A'}
                        </span>
                      </div>
                      <div className="flex justify-between text-sm">
                        <span className="text-gray-400">Unique Models Used</span>
                        <span className="text-white font-medium">
                          {modelComparison.length}
                        </span>
                      </div>
                    </div>
                  </div>
                </div>
              )}
            </div>
          )}
        </div>

        {/* Footer */}
        <div className="p-6 border-t border-gray-700">
          <button
            onClick={onClose}
            className="w-full bg-primary text-white py-2 rounded-lg hover:bg-purple-600 transition-colors"
          >
            Close
          </button>
        </div>
      </div>
    </div>
  );
};

export default AnalyticsModal;
