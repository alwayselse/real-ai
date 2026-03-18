import React from 'react';
import { NavLink } from 'react-router-dom';
import { MessageSquare, Database, Grid, User, Settings, Plus, Clock, Trash2, Edit2 } from 'lucide-react';
import { useTemporaryChat } from '../contexts/TemporaryChatContext';
import { useSession } from '../contexts/SessionContext';

interface SidebarProps {
  onNewChat: () => void;
}

const Sidebar: React.FC<SidebarProps> = ({ onNewChat }) => {
  const { isTemporaryMode, setTemporaryMode } = useTemporaryChat();
  const { sessions, currentSession, loadSession, deleteSession, renameSession, createNewSession } = useSession();
  const [editingId, setEditingId] = React.useState<string | null>(null);
  const [editTitle, setEditTitle] = React.useState('');
  
  const navItems = [
    { icon: MessageSquare, label: 'Chats', path: '/' },
    { icon: Database, label: 'Logs', path: '/logs' },
    { icon: Database, label: 'User Data', path: '/user-data' },
    { icon: Grid, label: 'Projects', path: '/projects' },
  ];

  const formatDate = (dateStr: string) => {
    const date = new Date(dateStr);
    const now = new Date();
    const diffMs = now.getTime() - date.getTime();
    const diffMins = Math.floor(diffMs / 60000);
    const diffHours = Math.floor(diffMs / 3600000);
    const diffDays = Math.floor(diffMs / 86400000);

    if (diffMins < 1) return 'Just now';
    if (diffMins < 60) return `${diffMins}m ago`;
    if (diffHours < 24) return `${diffHours}h ago`;
    if (diffDays < 7) return `${diffDays}d ago`;
    return date.toLocaleDateString();
  };

  const handleLoadSession = async (sessionId: string) => {
    try {
      await loadSession(sessionId);
    } catch (error) {
      console.error('Failed to load session:', error);
    }
  };

  const handleDelete = async (sessionId: string, e: React.MouseEvent) => {
    e.stopPropagation();
    if (window.confirm('Delete this conversation?')) {
      try {
        await deleteSession(sessionId);
      } catch (error) {
        console.error('Failed to delete session:', error);
      }
    }
  };

  const handleStartEdit = (session: any, e: React.MouseEvent) => {
    e.stopPropagation();
    setEditingId(session.id);
    setEditTitle(session.title);
  };

  const handleSaveEdit = async (sessionId: string) => {
    if (editTitle.trim()) {
      try {
        await renameSession(sessionId, editTitle.trim());
        setEditingId(null);
      } catch (error) {
        console.error('Failed to rename session:', error);
      }
    }
  };

  const handleNewChat = async () => {
    try {
      await createNewSession();
      onNewChat();
    } catch (error) {
      console.error('Failed to create session:', error);
    }
  };

  return (
    <div className="w-64 bg-dark-200 h-screen flex flex-col border-r border-gray-800">
      {/* Header */}
      <div className="p-4 border-b border-gray-800">
        <h1 className="text-xl font-bold text-white">Real-AI</h1>
      </div>

      {/* New Chat Button */}
      <div className="p-4">
        <button
          onClick={handleNewChat}
          className="w-full flex items-center gap-2 px-4 py-2 bg-dark-100 hover:bg-dark-300 text-gray-300 rounded-lg transition-colors"
        >
          <Plus size={18} />
          <span>New chat</span>
        </button>
      </div>

      {/* Navigation */}
      <nav className="px-2">
        {navItems.map((item) => (
          <NavLink
            key={item.path}
            to={item.path}
            className={({ isActive }) =>
              `flex items-center gap-3 px-4 py-3 mb-1 rounded-lg transition-colors ${
                isActive
                  ? 'bg-gray-700 text-white'
                  : 'text-gray-400 hover:bg-dark-100 hover:text-gray-300'
              }`
            }
          >
            <item.icon size={20} />
            <span>{item.label}</span>
          </NavLink>
        ))}
      </nav>

      {/* Recent Sessions */}
      <div className="flex-1 overflow-hidden flex flex-col px-2 mt-4">
        <div className="flex items-center justify-between px-4 mb-2">
          <h3 className="text-xs font-semibold text-gray-400 uppercase">Recent Chats</h3>
          <span className="text-xs text-gray-500">{sessions.length}</span>
        </div>
        
        <div className="flex-1 overflow-y-auto space-y-1">
          {sessions.slice(0, 10).map((session) => (
            <div
              key={session.id}
              onClick={() => handleLoadSession(session.id)}
              className={`group px-3 py-2 rounded-lg cursor-pointer transition-colors ${
                currentSession?.id === session.id
                  ? 'bg-gray-700 text-white'
                  : 'text-gray-300 hover:bg-dark-100'
              }`}
            >
              {editingId === session.id ? (
                <input
                  type="text"
                  value={editTitle}
                  onChange={(e) => setEditTitle(e.target.value)}
                  onBlur={() => handleSaveEdit(session.id)}
                  onKeyDown={(e) => {
                    if (e.key === 'Enter') handleSaveEdit(session.id);
                    if (e.key === 'Escape') setEditingId(null);
                  }}
                  onClick={(e) => e.stopPropagation()}
                  className="w-full px-2 py-1 bg-gray-700 text-white rounded border border-gray-600 focus:outline-none focus:border-blue-500 text-sm"
                  autoFocus
                />
              ) : (
                <>
                  <div className="flex items-start justify-between gap-2">
                    <div className="flex-1 min-w-0">
                      <div className="text-sm font-medium truncate">
                        {session.title}
                      </div>
                      <div className="text-xs text-gray-500 mt-1 flex items-center gap-2">
                        <Clock size={12} />
                        <span>{formatDate(session.updated_at)}</span>
                        <span>•</span>
                        <span>{session.message_count} msgs</span>
                      </div>
                    </div>
                    <div className="flex items-center gap-1 opacity-0 group-hover:opacity-100 transition-opacity">
                      <button
                        onClick={(e) => handleStartEdit(session, e)}
                        className="p-1 hover:bg-gray-600 rounded"
                        title="Rename"
                      >
                        <Edit2 size={14} />
                      </button>
                      <button
                        onClick={(e) => handleDelete(session.id, e)}
                        className="p-1 hover:bg-red-600 rounded"
                        title="Delete"
                      >
                        <Trash2 size={14} />
                      </button>
                    </div>
                  </div>
                </>
              )}
            </div>
          ))}
          
          {sessions.length === 0 && (
            <div className="text-center text-gray-500 text-sm py-4">
              No conversations yet
            </div>
          )}
        </div>
      </div>

      {/* Temporary Chat Toggle */}
      <div className="p-4 border-t border-gray-800">
        <div className="flex items-center justify-between text-sm">
          <span className="text-gray-400 uppercase text-xs font-semibold">Temporary Chat</span>
          <label className="relative inline-flex items-center cursor-pointer">
            <input 
              type="checkbox" 
              className="sr-only peer"
              checked={isTemporaryMode}
              onChange={(e) => setTemporaryMode(e.target.checked)}
            />
            <div className="w-11 h-6 bg-gray-700 peer-focus:outline-none rounded-full peer peer-checked:after:translate-x-full peer-checked:after:border-white after:content-[''] after:absolute after:top-[2px] after:left-[2px] after:bg-white after:border-gray-300 after:border after:rounded-full after:h-5 after:w-5 after:transition-all peer-checked:bg-primary"></div>
          </label>
        </div>
        {isTemporaryMode && (
          <p className="text-xs text-gray-500 mt-2">
            🔒 No logs • Private • Focus mode
          </p>
        )}
      </div>

      {/* Settings */}
      <div className="p-4 border-t border-gray-800">
        <NavLink
          to="/settings"
          className="flex items-center gap-3 px-4 py-3 text-gray-400 hover:bg-dark-100 hover:text-gray-300 rounded-lg transition-colors"
        >
          <Settings size={20} />
          <span>Settings</span>
        </NavLink>
      </div>

      {/* User */}
      <div className="p-4 border-t border-gray-800">
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 bg-primary rounded-full flex items-center justify-center">
            <User size={20} className="text-white" />
          </div>
          <div>
            <div className="text-sm font-medium text-white">User</div>
            <div className="text-xs text-gray-400">Free plan</div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Sidebar;
