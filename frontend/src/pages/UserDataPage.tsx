import { useState, useEffect } from 'react';
import { userContextAPI } from '../services/api';
import type { UserMemory, MemorySummary, MemoryImpact } from '../services/api';

export default function UserDataPage() {
  const [summary, setSummary] = useState<MemorySummary | null>(null);
  const [impact, setImpact] = useState<MemoryImpact | null>(null);
  const [memories, setMemories] = useState<UserMemory[]>([]);
  const [filter, setFilter] = useState<'all' | 'approved' | 'pending'>('all');
  const [loading, setLoading] = useState(true);
  const [activeTab, setActiveTab] = useState<'memories' | 'impact'>('memories');
  const [editingId, setEditingId] = useState<string | null>(null);
  const [editKey, setEditKey] = useState('');
  const [editValue, setEditValue] = useState('');

  useEffect(() => {
    loadData();
  }, [filter]);

  const loadData = async () => {
    try {
      setLoading(true);
      const [summaryData, impactData, memoriesData] = await Promise.all([
        userContextAPI.getSummary(),
        userContextAPI.getImpact(),
        userContextAPI.getMemories(filter),
      ]);
      setSummary(summaryData);
      setImpact(impactData);
      setMemories(memoriesData.memories);
    } catch (error) {
      console.error('Failed to load user context data:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleApprove = async (memoryId: string) => {
    try {
      await userContextAPI.approveMemory(memoryId);
      loadData(); // Reload to update counts and list
    } catch (error) {
      console.error('Failed to approve memory:', error);
    }
  };

  const handleDelete = async (memoryId: string) => {
    if (!confirm('Are you sure you want to delete this memory?')) return;
    try {
      await userContextAPI.deleteMemory(memoryId);
      loadData();
    } catch (error) {
      console.error('Failed to delete memory:', error);
    }
  };

  const startEdit = (memory: UserMemory) => {
    setEditingId(memory.id);
    setEditKey(memory.key);
    setEditValue(memory.value);
  };

  const cancelEdit = () => {
    setEditingId(null);
    setEditKey('');
    setEditValue('');
  };

  const saveEdit = async (memoryId: string) => {
    try {
      await userContextAPI.updateMemory(memoryId, editKey, editValue);
      setEditingId(null);
      loadData();
    } catch (error) {
      console.error('Failed to update memory:', error);
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center h-screen">
        <div className="text-gray-400">Loading user context...</div>
      </div>
    );
  }

  return (
    <div className="p-6 max-w-7xl mx-auto">
      <h1 className="text-3xl font-bold text-white mb-6">User Context Manufacturing</h1>

      {/* Statistics Cards */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-8">
        <div className="bg-gray-800 p-6 rounded-lg border border-gray-700">
          <div className="text-gray-400 text-sm mb-1">Total Memories</div>
          <div className="text-3xl font-bold text-white">{summary?.total_memories || 0}</div>
        </div>
        <div className="bg-gray-800 p-6 rounded-lg border border-gray-700">
          <div className="text-gray-400 text-sm mb-1">Approved</div>
          <div className="text-3xl font-bold text-green-400">{summary?.approved_count || 0}</div>
        </div>
        <div className="bg-gray-800 p-6 rounded-lg border border-gray-700">
          <div className="text-gray-400 text-sm mb-1">Pending Review</div>
          <div className="text-3xl font-bold text-yellow-400">{summary?.pending_review || 0}</div>
        </div>
        <div className="bg-gray-800 p-6 rounded-lg border border-gray-700">
          <div className="text-gray-400 text-sm mb-1">Total Conversations</div>
          <div className="text-3xl font-bold text-blue-400">{summary?.total_conversations || 0}</div>
        </div>
      </div>

      {/* Impact Card (when there's data) */}
      {impact && impact.conversations_using_context > 0 && (
        <div className="bg-gradient-to-r from-purple-900/30 to-blue-900/30 p-6 rounded-lg border border-purple-700/50 mb-8">
          <div className="flex items-center justify-between">
            <div>
              <div className="text-gray-300 text-sm mb-1">Confidence Improvement with Context</div>
              <div className="text-4xl font-bold text-white">
                +{(impact.confidence_improvement * 100).toFixed(1)}%
              </div>
              <div className="text-gray-400 text-sm mt-2">
                {impact.conversations_using_context} conversations used approved memories
              </div>
            </div>
            <div className="text-right">
              <div className="text-gray-400 text-xs">With Context</div>
              <div className="text-2xl font-bold text-green-400">
                {(impact.avg_confidence_with_context * 100).toFixed(1)}%
              </div>
              <div className="text-gray-400 text-xs mt-2">Without Context</div>
              <div className="text-xl text-gray-500">
                {(impact.avg_confidence_without_context * 100).toFixed(1)}%
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Tabs */}
      <div className="flex gap-4 mb-6 border-b border-gray-700">
        <button
          onClick={() => setActiveTab('memories')}
          className={`px-4 py-2 -mb-px ${
            activeTab === 'memories'
              ? 'border-b-2 border-blue-500 text-blue-400'
              : 'text-gray-400 hover:text-gray-300'
          }`}
        >
          Memories ({memories.length})
        </button>
        <button
          onClick={() => setActiveTab('impact')}
          className={`px-4 py-2 -mb-px ${
            activeTab === 'impact'
              ? 'border-b-2 border-blue-500 text-blue-400'
              : 'text-gray-400 hover:text-gray-300'
          }`}
        >
          Impact Analysis
        </button>
      </div>

      {/* Memories Tab */}
      {activeTab === 'memories' && (
        <>
          {/* Filter Buttons */}
          <div className="flex gap-2 mb-6">
            <button
              onClick={() => setFilter('all')}
              className={`px-4 py-2 rounded ${
                filter === 'all'
                  ? 'bg-blue-600 text-white'
                  : 'bg-gray-700 text-gray-300 hover:bg-gray-600'
              }`}
            >
              All
            </button>
            <button
              onClick={() => setFilter('approved')}
              className={`px-4 py-2 rounded ${
                filter === 'approved'
                  ? 'bg-green-600 text-white'
                  : 'bg-gray-700 text-gray-300 hover:bg-gray-600'
              }`}
            >
              Approved
            </button>
            <button
              onClick={() => setFilter('pending')}
              className={`px-4 py-2 rounded ${
                filter === 'pending'
                  ? 'bg-yellow-600 text-white'
                  : 'bg-gray-700 text-gray-300 hover:bg-gray-600'
              }`}
            >
              Pending Review
            </button>
          </div>

          {/* Memories Table */}
          {memories.length === 0 ? (
            <div className="bg-gray-800 p-12 rounded-lg border border-gray-700 text-center">
              <div className="text-gray-400 text-lg">No memories yet</div>
              <div className="text-gray-500 text-sm mt-2">
                Memories will be auto-extracted from your conversations
              </div>
            </div>
          ) : (
            <div className="bg-gray-800 rounded-lg border border-gray-700 overflow-hidden">
              <table className="w-full">
                <thead className="bg-gray-900">
                  <tr>
                    <th className="px-4 py-3 text-left text-xs font-medium text-gray-400 uppercase tracking-wider">
                      Key
                    </th>
                    <th className="px-4 py-3 text-left text-xs font-medium text-gray-400 uppercase tracking-wider">
                      Value
                    </th>
                    <th className="px-4 py-3 text-left text-xs font-medium text-gray-400 uppercase tracking-wider">
                      Status
                    </th>
                    <th className="px-4 py-3 text-left text-xs font-medium text-gray-400 uppercase tracking-wider">
                      Source
                    </th>
                    <th className="px-4 py-3 text-left text-xs font-medium text-gray-400 uppercase tracking-wider">
                      Created
                    </th>
                    <th className="px-4 py-3 text-right text-xs font-medium text-gray-400 uppercase tracking-wider">
                      Actions
                    </th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-gray-700">
                  {memories.map((memory) => (
                    <tr key={memory.id} className="hover:bg-gray-750">
                      {editingId === memory.id ? (
                        <>
                          <td className="px-4 py-3">
                            <input
                              type="text"
                              value={editKey}
                              onChange={(e) => setEditKey(e.target.value)}
                              className="bg-gray-700 text-white px-2 py-1 rounded w-full text-sm"
                            />
                          </td>
                          <td className="px-4 py-3">
                            <textarea
                              value={editValue}
                              onChange={(e) => setEditValue(e.target.value)}
                              className="bg-gray-700 text-white px-2 py-1 rounded w-full text-sm"
                              rows={2}
                            />
                          </td>
                          <td className="px-4 py-3">
                            <span
                              className={`px-2 py-1 rounded text-xs ${
                                memory.approved
                                  ? 'bg-green-900 text-green-300'
                                  : 'bg-yellow-900 text-yellow-300'
                              }`}
                            >
                              {memory.approved ? 'Approved' : 'Pending'}
                            </span>
                          </td>
                          <td className="px-4 py-3 text-gray-400 text-sm">{memory.source}</td>
                          <td className="px-4 py-3 text-gray-400 text-sm">
                            {new Date(memory.created_at).toLocaleDateString()}
                          </td>
                          <td className="px-4 py-3 text-right">
                            <button
                              onClick={() => saveEdit(memory.id)}
                              className="text-green-400 hover:text-green-300 text-sm mr-3"
                            >
                              Save
                            </button>
                            <button
                              onClick={cancelEdit}
                              className="text-gray-400 hover:text-gray-300 text-sm"
                            >
                              Cancel
                            </button>
                          </td>
                        </>
                      ) : (
                        <>
                          <td className="px-4 py-3 text-white text-sm font-medium">
                            {memory.key}
                          </td>
                          <td className="px-4 py-3 text-gray-300 text-sm max-w-md truncate">
                            {memory.value}
                          </td>
                          <td className="px-4 py-3">
                            <span
                              className={`px-2 py-1 rounded text-xs ${
                                memory.approved
                                  ? 'bg-green-900 text-green-300'
                                  : 'bg-yellow-900 text-yellow-300'
                              }`}
                            >
                              {memory.approved ? 'Approved' : 'Pending'}
                            </span>
                          </td>
                          <td className="px-4 py-3 text-gray-400 text-sm">{memory.source}</td>
                          <td className="px-4 py-3 text-gray-400 text-sm">
                            {new Date(memory.created_at).toLocaleDateString()}
                          </td>
                          <td className="px-4 py-3 text-right">
                            {!memory.approved && (
                              <button
                                onClick={() => handleApprove(memory.id)}
                                className="text-green-400 hover:text-green-300 text-sm mr-3"
                              >
                                Approve
                              </button>
                            )}
                            <button
                              onClick={() => startEdit(memory)}
                              className="text-blue-400 hover:text-blue-300 text-sm mr-3"
                            >
                              Edit
                            </button>
                            <button
                              onClick={() => handleDelete(memory.id)}
                              className="text-red-400 hover:text-red-300 text-sm"
                            >
                              Delete
                            </button>
                          </td>
                        </>
                      )}
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </>
      )}

      {/* Impact Analysis Tab */}
      {activeTab === 'impact' && impact && (
        <div className="space-y-6">
          <div className="bg-gray-800 p-6 rounded-lg border border-gray-700">
            <h2 className="text-xl font-bold text-white mb-4">Context Impact Metrics</h2>
            <div className="grid grid-cols-3 gap-6">
              <div>
                <div className="text-gray-400 text-sm mb-1">Avg Confidence (With Context)</div>
                <div className="text-2xl font-bold text-green-400">
                  {(impact.avg_confidence_with_context * 100).toFixed(1)}%
                </div>
              </div>
              <div>
                <div className="text-gray-400 text-sm mb-1">Avg Confidence (Without)</div>
                <div className="text-2xl font-bold text-gray-500">
                  {(impact.avg_confidence_without_context * 100).toFixed(1)}%
                </div>
              </div>
              <div>
                <div className="text-gray-400 text-sm mb-1">Improvement</div>
                <div className="text-2xl font-bold text-purple-400">
                  +{(impact.confidence_improvement * 100).toFixed(1)}%
                </div>
              </div>
            </div>
            <div className="mt-4 text-gray-400 text-sm">
              {impact.conversations_using_context} conversations used approved memories in their context
            </div>
          </div>

          {/* Approved Memories Being Used */}
          <div className="bg-gray-800 p-6 rounded-lg border border-gray-700">
            <h3 className="text-lg font-bold text-white mb-4">
              Active Memories ({impact.approved_memories.length})
            </h3>
            {impact.approved_memories.length === 0 ? (
              <div className="text-gray-400 text-center py-6">
                No approved memories yet. Approve memories to use them in conversations.
              </div>
            ) : (
              <div className="space-y-3">
                {impact.approved_memories.map((mem, idx) => (
                  <div key={idx} className="bg-gray-900 p-4 rounded border border-gray-700">
                    <div className="flex justify-between items-start">
                      <div className="flex-1">
                        <div className="text-sm text-gray-400 mb-1">{mem.key}</div>
                        <div className="text-white">{mem.value}</div>
                      </div>
                      <div className="text-xs text-gray-500 ml-4">
                        {new Date(mem.created_at).toLocaleDateString()}
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
}
