import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { 
  ArrowLeft, Edit2, Trash2, Check, X, Plus, BookOpen, 
  MessageSquare, CheckCircle, XCircle, Clock, Send 
} from 'lucide-react';
import { projectsAPI, type ProjectDetail, type ProjectMemory } from '../api/projects';
import { useSession } from '../contexts/SessionContext';

const ProjectDetailPage: React.FC = () => {
  const { projectId } = useParams<{ projectId: string }>();
  const navigate = useNavigate();
  const { createNewSession, setProjectId } = useSession();
  
  const [project, setProject] = useState<ProjectDetail | null>(null);
  const [loading, setLoading] = useState(true);
  const [activeTab, setActiveTab] = useState<'memories' | 'sessions'>('memories');
  
  // Memory editing state
  const [editingMemoryId, setEditingMemoryId] = useState<number | null>(null);
  const [editKey, setEditKey] = useState('');
  const [editValue, setEditValue] = useState('');
  
  // New memory state
  const [showAddMemory, setShowAddMemory] = useState(false);
  const [newKey, setNewKey] = useState('');
  const [newValue, setNewValue] = useState('');
  
  // Session chatbox state
  const [sessionInput, setSessionInput] = useState('');
  
  useEffect(() => {
    if (projectId) {
      loadProject();
    }
  }, [projectId]);
  
  const loadProject = async () => {
    if (!projectId) return;
    
    try {
      setLoading(true);
      const data = await projectsAPI.getProject(projectId);
      setProject(data);
    } catch (error) {
      console.error('Failed to load project:', error);
    } finally {
      setLoading(false);
    }
  };
  
  const handleStartEdit = (memory: ProjectMemory) => {
    setEditingMemoryId(memory.id);
    setEditKey(memory.key);
    setEditValue(memory.value);
  };
  
  const handleSaveEdit = async () => {
    if (!editingMemoryId) return;
    
    try {
      await projectsAPI.updateMemory(editingMemoryId, {
        key: editKey,
        value: editValue,
      });
      
      setEditingMemoryId(null);
      loadProject();
    } catch (error) {
      console.error('Failed to update memory:', error);
    }
  };
  
  const handleCancelEdit = () => {
    setEditingMemoryId(null);
    setEditKey('');
    setEditValue('');
  };
  
  const handleDeleteMemory = async (memoryId: number) => {
    if (!confirm('Delete this memory?')) return;
    
    try {
      await projectsAPI.deleteMemory(memoryId);
      loadProject();
    } catch (error) {
      console.error('Failed to delete memory:', error);
    }
  };
  
  const handleToggleApproval = async (memory: ProjectMemory) => {
    try {
      await projectsAPI.updateMemory(memory.id, {
        approved: !memory.approved,
      });
      loadProject();
    } catch (error) {
      console.error('Failed to toggle approval:', error);
    }
  };
  
  const handleAddMemory = async () => {
    if (!projectId || !newKey.trim() || !newValue.trim()) return;
    
    try {
      await projectsAPI.createMemory(projectId, {
        key: newKey,
        value: newValue,
      });
      
      setNewKey('');
      setNewValue('');
      setShowAddMemory(false);
      loadProject();
    } catch (error) {
      console.error('Failed to create memory:', error);
    }
  };
  
  const handleOpenSession = (sessionId: string) => {
    navigate(`/chat?session=${sessionId}`);
  };
  
  const handleStartNewSession = async () => {
    if (!projectId || !sessionInput.trim()) return;
    
    try {
      setProjectId(projectId);
      const newSession = await createNewSession(projectId);
      navigate(`/chat?session=${newSession.id}&initialMessage=${encodeURIComponent(sessionInput)}`);
    } catch (error) {
      console.error('Failed to start new session:', error);
    }
  };
  
  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleStartNewSession();
    }
  };
  
  if (loading) {
    return (
      <div className="h-full flex items-center justify-center bg-dark-300">
        <div className="text-gray-400">Loading project...</div>
      </div>
    );
  }
  
  if (!project) {
    return (
      <div className="h-full flex items-center justify-center bg-dark-300">
        <div className="text-center">
          <p className="text-gray-400 mb-4">Project not found</p>
          <button
            onClick={() => navigate('/projects')}
            className="text-primary hover:underline"
          >
            Back to Projects
          </button>
        </div>
      </div>
    );
  }
  
  return (
    <div className="h-full flex flex-col bg-dark-300">
      {/* Header */}
      <div className="border-b border-gray-800 p-6">
        <button
          onClick={() => navigate('/projects')}
          className="flex items-center gap-2 text-gray-400 hover:text-white mb-4 transition-colors"
        >
          <ArrowLeft size={18} />
          <span>Back to Projects</span>
        </button>
        
        <div className="flex items-start justify-between">
          <div>
            <h1 className="text-2xl font-bold text-white">{project.name}</h1>
            {project.description && (
              <p className="text-gray-400 text-sm mt-2">{project.description}</p>
            )}
            <div className="flex items-center gap-6 mt-4 text-sm text-gray-400">
              <div className="flex items-center gap-2">
                <MessageSquare size={16} />
                <span>{project.session_count} sessions</span>
              </div>
              <div className="flex items-center gap-2">
                <BookOpen size={16} />
                <span>{project.memory_count} approved memories</span>
              </div>
            </div>
          </div>
        </div>
      </div>
      
      {/* Tabs */}
      <div className="border-b border-gray-800 px-6">
        <div className="flex gap-6">
          <button
            onClick={() => setActiveTab('memories')}
            className={`py-3 border-b-2 transition-colors ${
              activeTab === 'memories'
                ? 'border-primary text-white'
                : 'border-transparent text-gray-400 hover:text-white'
            }`}
          >
            <div className="flex items-center gap-2">
              <BookOpen size={18} />
              <span>Memories</span>
            </div>
          </button>
          <button
            onClick={() => setActiveTab('sessions')}
            className={`py-3 border-b-2 transition-colors ${
              activeTab === 'sessions'
                ? 'border-primary text-white'
                : 'border-transparent text-gray-400 hover:text-white'
            }`}
          >
            <div className="flex items-center gap-2">
              <MessageSquare size={18} />
              <span>Sessions</span>
            </div>
          </button>
        </div>
      </div>
      
      {/* Content */}
      <div className="flex-1 overflow-y-auto p-6">
        {activeTab === 'memories' ? (
          <div className="max-w-4xl mx-auto space-y-4">
            {/* Add Memory Button */}
            {!showAddMemory && (
              <button
                onClick={() => setShowAddMemory(true)}
                className="w-full py-3 border-2 border-dashed border-gray-700 rounded-lg text-gray-400 hover:border-primary hover:text-primary transition-colors flex items-center justify-center gap-2"
              >
                <Plus size={18} />
                <span>Add Memory</span>
              </button>
            )}
            
            {/* Add Memory Form */}
            {showAddMemory && (
              <div className="bg-dark-200 border border-gray-700 rounded-lg p-4 space-y-3">
                <div>
                  <label className="block text-xs text-gray-400 mb-1 uppercase">Key</label>
                  <input
                    type="text"
                    value={newKey}
                    onChange={(e) => setNewKey(e.target.value)}
                    placeholder="e.g. project_goal, tech_stack"
                    className="w-full bg-dark-300 border border-gray-700 rounded px-3 py-2 text-white text-sm outline-none focus:border-primary"
                  />
                </div>
                <div>
                  <label className="block text-xs text-gray-400 mb-1 uppercase">Value</label>
                  <textarea
                    value={newValue}
                    onChange={(e) => setNewValue(e.target.value)}
                    placeholder="Memory content..."
                    className="w-full bg-dark-300 border border-gray-700 rounded px-3 py-2 text-white text-sm outline-none focus:border-primary resize-none"
                    rows={3}
                  />
                </div>
                <div className="flex gap-2">
                  <button
                    onClick={handleAddMemory}
                    className="flex-1 bg-primary text-white py-2 rounded hover:bg-purple-600 transition-colors flex items-center justify-center gap-2"
                  >
                    <Check size={16} />
                    <span>Add</span>
                  </button>
                  <button
                    onClick={() => {
                      setShowAddMemory(false);
                      setNewKey('');
                      setNewValue('');
                    }}
                    className="flex-1 bg-gray-700 text-gray-300 py-2 rounded hover:bg-gray-600 transition-colors flex items-center justify-center gap-2"
                  >
                    <X size={16} />
                    <span>Cancel</span>
                  </button>
                </div>
              </div>
            )}
            
            {/* Memories List */}
            {project.memories.length === 0 ? (
              <div className="text-center py-12 text-gray-400">
                <BookOpen size={48} className="mx-auto mb-4 text-gray-600" />
                <p className="text-lg mb-2">No memories yet</p>
                <p className="text-sm">Add memories manually or they'll be extracted from chat sessions</p>
              </div>
            ) : (
              project.memories.map((memory) => (
                <div
                  key={memory.id}
                  className={`bg-dark-200 border rounded-lg p-4 ${
                    memory.approved ? 'border-green-500 border-opacity-30' : 'border-gray-700'
                  }`}
                >
                  {editingMemoryId === memory.id ? (
                    // Edit mode
                    <div className="space-y-3">
                      <div>
                        <label className="block text-xs text-gray-400 mb-1 uppercase">Key</label>
                        <input
                          type="text"
                          value={editKey}
                          onChange={(e) => setEditKey(e.target.value)}
                          className="w-full bg-dark-300 border border-gray-700 rounded px-3 py-2 text-white text-sm outline-none focus:border-primary"
                        />
                      </div>
                      <div>
                        <label className="block text-xs text-gray-400 mb-1 uppercase">Value</label>
                        <textarea
                          value={editValue}
                          onChange={(e) => setEditValue(e.target.value)}
                          className="w-full bg-dark-300 border border-gray-700 rounded px-3 py-2 text-white text-sm outline-none focus:border-primary resize-none"
                          rows={3}
                        />
                      </div>
                      <div className="flex gap-2">
                        <button
                          onClick={handleSaveEdit}
                          className="flex-1 bg-primary text-white py-2 rounded hover:bg-purple-600 transition-colors flex items-center justify-center gap-2"
                        >
                          <Check size={16} />
                          <span>Save</span>
                        </button>
                        <button
                          onClick={handleCancelEdit}
                          className="flex-1 bg-gray-700 text-gray-300 py-2 rounded hover:bg-gray-600 transition-colors flex items-center justify-center gap-2"
                        >
                          <X size={16} />
                          <span>Cancel</span>
                        </button>
                      </div>
                    </div>
                  ) : (
                    // View mode
                    <div>
                      <div className="flex items-start justify-between mb-2">
                        <div className="flex items-center gap-3">
                          <span className="text-xs font-mono text-primary bg-primary bg-opacity-10 px-2 py-1 rounded">
                            {memory.key}
                          </span>
                          <button
                            onClick={() => handleToggleApproval(memory)}
                            className={`flex items-center gap-1 text-xs ${
                              memory.approved ? 'text-green-400' : 'text-gray-400'
                            } hover:text-green-300 transition-colors`}
                            title={memory.approved ? 'Approved' : 'Not approved'}
                          >
                            {memory.approved ? <CheckCircle size={14} /> : <XCircle size={14} />}
                            <span>{memory.approved ? 'Approved' : 'Pending'}</span>
                          </button>
                        </div>
                        <div className="flex items-center gap-2">
                          <button
                            onClick={() => handleStartEdit(memory)}
                            className="p-1 hover:bg-gray-700 rounded transition-colors"
                            title="Edit"
                          >
                            <Edit2 size={14} className="text-gray-400" />
                          </button>
                          <button
                            onClick={() => handleDeleteMemory(memory.id)}
                            className="p-1 hover:bg-red-500 hover:bg-opacity-20 rounded transition-colors"
                            title="Delete"
                          >
                            <Trash2 size={14} className="text-red-400" />
                          </button>
                        </div>
                      </div>
                      <p className="text-white text-sm mb-2">{memory.value}</p>
                      <div className="flex items-center gap-4 text-xs text-gray-500">
                        <span>Source: {memory.source}</span>
                        <span>Added: {new Date(memory.created_at).toLocaleDateString()}</span>
                      </div>
                    </div>
                  )}
                </div>
              ))
            )}
          </div>
        ) : (
          // Sessions Tab
          <div className="max-w-4xl mx-auto">
            {/* Chatbox - 48px (0.5 inches) below tab line */}
            <div className="mt-12 mb-5">
              <div className="bg-dark-200 rounded-lg border border-gray-700 focus-within:border-primary transition-colors">
                <textarea
                  value={sessionInput}
                  onChange={(e) => setSessionInput(e.target.value)}
                  onKeyPress={handleKeyPress}
                  placeholder="Start a new conversation in this project..."
                  className="w-full bg-transparent text-white p-4 resize-none outline-none"
                  rows={3}
                />
                <div className="flex items-center justify-between px-4 pb-3">
                  <div className="text-xs text-gray-400">
                    Press Enter to start • Shift + Enter for new line
                  </div>
                  <button
                    onClick={handleStartNewSession}
                    disabled={!sessionInput.trim()}
                    className="bg-primary text-white px-4 py-2 rounded-lg hover:bg-purple-600 transition-colors disabled:opacity-50 disabled:cursor-not-allowed flex items-center gap-2"
                  >
                    <Send size={16} />
                    <span>Start Chat</span>
                  </button>
                </div>
              </div>
            </div>
            
            {/* Sessions List - 19px (0.2 inches) below chatbox */}
            <div className="space-y-3">
              {project.sessions.length === 0 ? (
                <div className="text-center py-8 text-gray-400">
                  <MessageSquare size={40} className="mx-auto mb-3 text-gray-600" />
                  <p className="text-sm">No sessions yet</p>
                  <p className="text-xs text-gray-500 mt-1">Use the chatbox above to start your first conversation</p>
                </div>
              ) : (
                project.sessions.map((session) => (
                  <div
                    key={session.id}
                    onClick={() => handleOpenSession(session.id)}
                    className="bg-dark-200 border border-gray-700 rounded-lg p-4 hover:border-primary transition-colors cursor-pointer"
                  >
                    <div className="flex items-start justify-between">
                      <div className="flex-1">
                        <h3 className="text-white font-medium mb-1">{session.title}</h3>
                        <div className="flex items-center gap-4 text-xs text-gray-400">
                          <span>{session.message_count} messages</span>
                          <span>Updated: {new Date(session.updated_at).toLocaleDateString()}</span>
                        </div>
                      </div>
                      <Clock size={16} className="text-gray-500" />
                    </div>
                  </div>
                ))
              )}
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

export default ProjectDetailPage;
