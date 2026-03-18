import React from 'react';
import { AlertTriangle, Copy, Flag } from 'lucide-react';

interface HallucinationWarningProps {
  confidence: number;
  analysis?: any;
  onCopy: () => void;
  onReport: () => void;
}

const HallucinationWarning: React.FC<HallucinationWarningProps> = ({
  confidence,
  analysis,
  onCopy,
  onReport,
}) => {
  const isLowConfidence = confidence < 0.7;

  if (!isLowConfidence) {
    // Show copy button for high confidence answers
    return (
      <div className="flex items-center gap-2 mt-3 pt-3 border-t border-gray-700">
        <button
          onClick={onCopy}
          className="flex items-center gap-2 px-3 py-1.5 text-xs bg-dark-300 hover:bg-dark-100 text-gray-300 rounded-lg transition-colors"
        >
          <Copy size={14} />
          <span>Copy</span>
        </button>
        <span className="text-xs text-gray-500">
          Confidence: {(confidence * 100).toFixed(0)}%
        </span>
      </div>
    );
  }

  return (
    <div className="mt-3 pt-3 border-t border-gray-700">
      <div className="flex items-start gap-2 p-3 bg-amber-900 bg-opacity-30 border border-amber-700 rounded-lg">
        <AlertTriangle size={18} className="text-amber-500 mt-0.5 flex-shrink-0" />
        <div className="flex-1">
          <div className="flex items-center justify-between">
            <span className="text-sm font-medium text-amber-400">
              Potential Hallucination Warning
            </span>
            <span className="text-xs text-amber-500">
              {(confidence * 100).toFixed(0)}% confidence
            </span>
          </div>
          {analysis && (
            <div className="mt-2 text-xs text-gray-300 space-y-1">
              {analysis.overconfidence_detected && (
                <div>• Overconfident language detected</div>
              )}
              {!analysis.memory_grounded && (
                <div>• Not grounded in memory</div>
              )}
              {analysis.total_signals > 0 && (
                <div>• {analysis.total_signals} potential issues found</div>
              )}
            </div>
          )}
        </div>
      </div>
      
      <div className="flex items-center gap-2 mt-2">
        <button
          onClick={onCopy}
          className="flex items-center gap-2 px-3 py-1.5 text-xs bg-dark-300 hover:bg-dark-100 text-gray-300 rounded-lg transition-colors"
        >
          <Copy size={14} />
          <span>Copy</span>
        </button>
        <button
          onClick={onReport}
          className="flex items-center gap-2 px-3 py-1.5 text-xs bg-amber-900 hover:bg-amber-800 text-amber-300 rounded-lg transition-colors"
        >
          <Flag size={14} />
          <span>Report</span>
        </button>
      </div>
    </div>
  );
};

export default HallucinationWarning;
