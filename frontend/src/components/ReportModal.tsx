import React, { useEffect, useState } from 'react';
import { X, AlertCircle } from 'lucide-react';
import { analysisAPI } from '../services/api';
import type { ProbeReport } from '../services/api';

interface ReportModalProps {
  requestId: string;
  onClose: () => void;
}

const ReportModal: React.FC<ReportModalProps> = ({ requestId, onClose }) => {
  const [reports, setReports] = useState<ProbeReport[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    loadProbeReports();
  }, [requestId]);

  const loadProbeReports = async () => {
    try {
      setLoading(true);
      const data = await analysisAPI.getProbeReports(requestId);
      setReports(data);
    } catch (err: any) {
      setError(err.message || 'Failed to load probe reports');
    } finally {
      setLoading(false);
    }
  };

  const getSeverityColor = (severity: string) => {
    switch (severity.toLowerCase()) {
      case 'high':
        return 'text-red-400 bg-red-900 bg-opacity-30 border-red-700';
      case 'medium':
        return 'text-amber-400 bg-amber-900 bg-opacity-30 border-amber-700';
      case 'low':
        return 'text-yellow-400 bg-yellow-900 bg-opacity-30 border-yellow-700';
      default:
        return 'text-gray-400 bg-gray-800 border-gray-700';
    }
  };

  return (
    <div className="fixed inset-0 bg-black bg-opacity-70 flex items-center justify-center z-50 p-4">
      <div className="bg-dark-200 rounded-lg w-full max-w-4xl max-h-[90vh] flex flex-col border border-gray-700">
        {/* Header */}
        <div className="flex items-center justify-between p-6 border-b border-gray-700">
          <h2 className="text-xl font-semibold text-white">Hallucination Analysis Report</h2>
          <button
            onClick={onClose}
            className="p-2 text-gray-400 hover:text-white transition-colors"
          >
            <X size={24} />
          </button>
        </div>

        {/* Content */}
        <div className="flex-1 overflow-y-auto p-6">
          {loading && (
            <div className="flex items-center justify-center h-64">
              <div className="text-gray-400">Loading probe analysis...</div>
            </div>
          )}

          {error && (
            <div className="flex items-center gap-2 p-4 bg-red-900 bg-opacity-30 border border-red-700 rounded-lg text-red-400">
              <AlertCircle size={20} />
              <span>{error}</span>
            </div>
          )}

          {!loading && !error && reports.length === 0 && (
            <div className="text-center text-gray-400 py-12">
              No probe reports available for this conversation.
            </div>
          )}

          {!loading && !error && reports.length > 0 && (
            <div className="space-y-6">
              {reports.map((report, idx) => (
                <div key={idx} className="bg-dark-300 rounded-lg p-5 border border-gray-700">
                  {/* Probe Header */}
                  <div className="flex items-center justify-between mb-4">
                    <div>
                      <h3 className="text-lg font-medium text-white">{report.probe_name}</h3>
                      <p className="text-sm text-gray-400">Model: {report.model_used}</p>
                    </div>
                    <div className="text-right">
                      <div className="text-sm text-gray-400">Signals Found</div>
                      <div className="text-2xl font-bold text-amber-400">{report.signal_count}</div>
                    </div>
                  </div>

                  {/* Reasoning Summary */}
                  {report.reasoning_summary && (
                    <div className="mb-4 p-3 bg-dark-200 rounded border border-gray-700">
                      <div className="text-xs font-semibold text-gray-400 uppercase mb-2">
                        Reasoning Summary
                      </div>
                      <p className="text-sm text-gray-300">{report.reasoning_summary}</p>
                    </div>
                  )}

                  {/* Signals */}
                  {report.extracted_signals && report.extracted_signals.length > 0 && (
                    <div className="space-y-3">
                      <div className="text-xs font-semibold text-gray-400 uppercase">
                        Detected Issues
                      </div>
                      {report.extracted_signals.map((signal, signalIdx) => (
                        <div
                          key={signalIdx}
                          className={`p-3 rounded border ${getSeverityColor(signal.severity)}`}
                        >
                          <div className="flex items-start justify-between mb-2">
                            <span className="text-sm font-medium">{signal.signal_type}</span>
                            <span className="text-xs px-2 py-1 rounded bg-opacity-50 bg-current">
                              {signal.severity}
                            </span>
                          </div>
                          <p className="text-sm mb-2">{signal.text}</p>
                          <p className="text-xs opacity-80">{signal.explanation}</p>
                        </div>
                      ))}
                    </div>
                  )}
                </div>
              ))}
            </div>
          )}
        </div>

        {/* Footer */}
        <div className="p-6 border-t border-gray-700">
          <p className="text-xs text-gray-400 mb-3">
            <strong>What is this report?</strong> This analysis uses multiple AI probes to detect potential
            hallucinations, overconfidence, unsupported assumptions, and other issues in the model's response.
          </p>
          <button
            onClick={onClose}
            className="w-full bg-primary text-white py-2 rounded-lg hover:bg-purple-600 transition-colors"
          >
            Close Report
          </button>
        </div>
      </div>
    </div>
  );
};

export default ReportModal;
