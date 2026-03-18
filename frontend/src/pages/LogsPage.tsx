import React, { useEffect, useState } from 'react';
import { BarChart3, Download, RefreshCw, ChevronLeft, ChevronRight } from 'lucide-react';
import { analyticsAPI } from '../services/api';
import type { Conversation } from '../services/api';
import AnalyticsModal from '../components/AnalyticsModal';

const LogsPage: React.FC = () => {
  const [conversations, setConversations] = useState<Conversation[]>([]);
  const [loading, setLoading] = useState(true);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(0);
  const [limit] = useState(50);
  const [sortBy, setSortBy] = useState('created_at');
  const [sortOrder, setSortOrder] = useState<'asc' | 'desc'>('desc');
  const [showAnalytics, setShowAnalytics] = useState(false);

  useEffect(() => {
    loadConversations();
  }, [page, sortBy, sortOrder]);

  const loadConversations = async () => {
    try {
      setLoading(true);
      const data = await analyticsAPI.getConversations({
        limit,
        offset: page * limit,
        sort_by: sortBy,
        sort_order: sortOrder,
      });
      setConversations(data.conversations);
      setTotal(data.total);
    } catch (error) {
      console.error('Failed to load conversations:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleSort = (column: string) => {
    if (sortBy === column) {
      setSortOrder(sortOrder === 'asc' ? 'desc' : 'asc');
    } else {
      setSortBy(column);
      setSortOrder('desc');
    }
  };

  const handleExport = async () => {
    try {
      const blob = await analyticsAPI.exportCSV();
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `real-ai-logs-${new Date().toISOString().split('T')[0]}.csv`;
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);
      window.URL.revokeObjectURL(url);
    } catch (error) {
      console.error('Export failed:', error);
    }
  };

  const getConfidenceColor = (score: number) => {
    if (score >= 0.7) return 'text-green-400';
    if (score >= 0.5) return 'text-amber-400';
    return 'text-red-400';
  };

  const totalPages = Math.ceil(total / limit);

  return (
    <div className="h-full flex flex-col bg-dark-300">
      {/* Header */}
      <div className="border-b border-gray-800 p-6">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-2xl font-bold text-white">Conversation Logs</h1>
            <p className="text-gray-400 text-sm mt-1">
              {total} total conversations
            </p>
          </div>
          <div className="flex items-center gap-3">
            <button
              onClick={() => setShowAnalytics(true)}
              className="flex items-center gap-2 px-4 py-2 bg-primary text-white rounded-lg hover:bg-purple-600 transition-colors"
            >
              <BarChart3 size={18} />
              <span>Analytics</span>
            </button>
            <button
              onClick={handleExport}
              className="flex items-center gap-2 px-4 py-2 bg-dark-200 text-gray-300 rounded-lg hover:bg-dark-100 transition-colors border border-gray-700"
            >
              <Download size={18} />
              <span>Export CSV</span>
            </button>
            <button
              onClick={loadConversations}
              className="p-2 bg-dark-200 text-gray-300 rounded-lg hover:bg-dark-100 transition-colors border border-gray-700"
            >
              <RefreshCw size={18} />
            </button>
          </div>
        </div>
      </div>

      {/* Table */}
      <div className="flex-1 overflow-x-auto">
        {loading ? (
          <div className="flex items-center justify-center h-full">
            <div className="text-gray-400">Loading logs...</div>
          </div>
        ) : conversations.length === 0 ? (
          <div className="flex items-center justify-center h-full">
            <div className="text-center text-gray-400">
              <p className="text-lg mb-2">No conversation logs yet</p>
              <p className="text-sm">Start chatting to see logs appear here</p>
            </div>
          </div>
        ) : (
          <table className="w-full text-sm">
            <thead className="bg-dark-200 border-b border-gray-800 sticky top-0">
              <tr>
                <th
                  onClick={() => handleSort('created_at')}
                  className="text-left p-4 text-gray-300 font-medium cursor-pointer hover:text-white"
                >
                  Timestamp {sortBy === 'created_at' && (sortOrder === 'asc' ? '↑' : '↓')}
                </th>
                <th
                  onClick={() => handleSort('model_id')}
                  className="text-left p-4 text-gray-300 font-medium cursor-pointer hover:text-white"
                >
                  Model {sortBy === 'model_id' && (sortOrder === 'asc' ? '↑' : '↓')}
                </th>
                <th className="text-left p-4 text-gray-300 font-medium">Query</th>
                <th className="text-left p-4 text-gray-300 font-medium">Answer</th>
                <th
                  onClick={() => handleSort('confidence_score')}
                  className="text-left p-4 text-gray-300 font-medium cursor-pointer hover:text-white"
                >
                  Confidence {sortBy === 'confidence_score' && (sortOrder === 'asc' ? '↑' : '↓')}
                </th>
                <th
                  onClick={() => handleSort('total_signals')}
                  className="text-left p-4 text-gray-300 font-medium cursor-pointer hover:text-white"
                >
                  Signals {sortBy === 'total_signals' && (sortOrder === 'asc' ? '↑' : '↓')}
                </th>
                <th
                  onClick={() => handleSort('execution_time_ms')}
                  className="text-left p-4 text-gray-300 font-medium cursor-pointer hover:text-white"
                >
                  Time (ms) {sortBy === 'execution_time_ms' && (sortOrder === 'asc' ? '↑' : '↓')}
                </th>
                <th className="text-left p-4 text-gray-300 font-medium">Probes</th>
              </tr>
            </thead>
            <tbody>
              {conversations.map((conv) => (
                <tr
                  key={conv.id}
                  className="border-b border-gray-800 hover:bg-dark-200 transition-colors"
                >
                  <td className="p-4 text-gray-400">
                    {new Date(conv.timestamp).toLocaleString()}
                  </td>
                  <td className="p-4 text-gray-300">{conv.model_id}</td>
                  <td className="p-4 text-gray-300 max-w-xs truncate">
                    {conv.query}
                  </td>
                  <td className="p-4 text-gray-300 max-w-xs truncate">
                    {conv.answer}
                  </td>
                  <td className={`p-4 font-medium ${getConfidenceColor(conv.confidence_score)}`}>
                    {(conv.confidence_score * 100).toFixed(0)}%
                  </td>
                  <td className="p-4 text-gray-300">{conv.total_signals}</td>
                  <td className="p-4 text-gray-300">{conv.execution_time_ms}</td>
                  <td className="p-4">
                    <span
                      className={`px-2 py-1 text-xs rounded ${
                        conv.probes_enabled
                          ? 'bg-green-900 bg-opacity-30 text-green-400'
                          : 'bg-gray-800 text-gray-500'
                      }`}
                    >
                      {conv.probes_enabled ? 'Enabled' : 'Disabled'}
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>

      {/* Pagination */}
      {!loading && conversations.length > 0 && (
        <div className="border-t border-gray-800 p-4 flex items-center justify-between">
          <div className="text-sm text-gray-400">
            Showing {page * limit + 1} - {Math.min((page + 1) * limit, total)} of {total}
          </div>
          <div className="flex items-center gap-2">
            <button
              onClick={() => setPage(Math.max(0, page - 1))}
              disabled={page === 0}
              className="p-2 bg-dark-200 text-gray-300 rounded-lg hover:bg-dark-100 disabled:opacity-50 disabled:cursor-not-allowed transition-colors border border-gray-700"
            >
              <ChevronLeft size={18} />
            </button>
            <span className="text-sm text-gray-400">
              Page {page + 1} of {totalPages}
            </span>
            <button
              onClick={() => setPage(Math.min(totalPages - 1, page + 1))}
              disabled={page >= totalPages - 1}
              className="p-2 bg-dark-200 text-gray-300 rounded-lg hover:bg-dark-100 disabled:opacity-50 disabled:cursor-not-allowed transition-colors border border-gray-700"
            >
              <ChevronRight size={18} />
            </button>
          </div>
        </div>
      )}

      {/* Analytics Modal */}
      {showAnalytics && (
        <AnalyticsModal onClose={() => setShowAnalytics(false)} />
      )}
    </div>
  );
};

export default LogsPage;
