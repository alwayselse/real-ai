/**
 * Session Context Provider
 * Manages active chat sessions and provides session operations
 */
import React, { createContext, useContext, useState, useEffect } from 'react';
import type { ReactNode } from 'react';
import { sessionsAPI } from '../api/sessions';
import type { ChatSession, ConversationMessage } from '../api/sessions';

interface SessionContextType {
  // Current session
  currentSession: ChatSession | null;
  currentMessages: ConversationMessage[];
  currentProjectId: string | null;
  
  // All sessions list
  sessions: ChatSession[];
  isLoadingSessions: boolean;
  
  // Operations
  createNewSession: (projectId?: string | null) => Promise<ChatSession>;
  loadSession: (sessionId: string) => Promise<void>;
  deleteSession: (sessionId: string) => Promise<void>;
  archiveSession: (sessionId: string) => Promise<void>;
  renameSession: (sessionId: string, newTitle: string) => Promise<void>;
  refreshSessions: () => Promise<void>;
  setProjectId: (projectId: string | null) => void;
  
  // State management
  clearCurrentSession: () => void;
}

const SessionContext = createContext<SessionContextType | undefined>(undefined);

interface SessionProviderProps {
  children: ReactNode;
}

export const SessionProvider: React.FC<SessionProviderProps> = ({ children }) => {
  const [currentSession, setCurrentSession] = useState<ChatSession | null>(null);
  const [currentMessages, setCurrentMessages] = useState<ConversationMessage[]>([]);
  const [currentProjectId, setCurrentProjectId] = useState<string | null>(null);
  const [sessions, setSessions] = useState<ChatSession[]>([]);
  const [isLoadingSessions, setIsLoadingSessions] = useState(false);

  // Load sessions on mount
  useEffect(() => {
    refreshSessions();
    
    // Try to restore last session from localStorage
    const lastSessionId = localStorage.getItem('last_session_id');
    if (lastSessionId) {
      loadSession(lastSessionId).catch(() => {
        // If loading fails, clear the stored session
        localStorage.removeItem('last_session_id');
      });
    }
  }, []);

  const refreshSessions = async () => {
    setIsLoadingSessions(true);
    try {
      const fetchedSessions = await sessionsAPI.listSessions(50, false, false);
      setSessions(fetchedSessions);
    } catch (error) {
      console.error('Failed to load sessions:', error);
    } finally {
      setIsLoadingSessions(false);
    }
  };

  const createNewSession = async (projectId?: string | null): Promise<ChatSession> => {
    try {
      const newSession = await sessionsAPI.createSession({
        title: 'New Conversation',
        is_temporary: false,
        project_id: projectId || currentProjectId,
      });
      
      setCurrentSession(newSession);
      setCurrentMessages([]);
      localStorage.setItem('last_session_id', newSession.id);
      
      await refreshSessions();
      return newSession;
    } catch (error) {
      console.error('Failed to create session:', error);
      throw error;
    }
  };

  const loadSession = async (sessionId: string) => {
    try {
      const { session, messages } = await sessionsAPI.getSession(sessionId);
      
      setCurrentSession(session);
      setCurrentMessages(messages);
      localStorage.setItem('last_session_id', session.id);
      
    } catch (error) {
      console.error('Failed to load session:', error);
      throw error;
    }
  };

  const deleteSession = async (sessionId: string) => {
    try {
      await sessionsAPI.deleteSession(sessionId);
      
      // If deleting current session, clear it
      if (currentSession?.id === sessionId) {
        setCurrentSession(null);
        setCurrentMessages([]);
        localStorage.removeItem('last_session_id');
      }
      
      await refreshSessions();
    } catch (error) {
      console.error('Failed to delete session:', error);
      throw error;
    }
  };

  const archiveSession = async (sessionId: string) => {
    try {
      await sessionsAPI.archiveSession(sessionId);
      
      // If archiving current session, clear it
      if (currentSession?.id === sessionId) {
        setCurrentSession(null);
        setCurrentMessages([]);
        localStorage.removeItem('last_session_id');
      }
      
      await refreshSessions();
    } catch (error) {
      console.error('Failed to archive session:', error);
      throw error;
    }
  };

  const renameSession = async (sessionId: string, newTitle: string) => {
    try {
      const updatedSession = await sessionsAPI.updateSession(sessionId, {
        title: newTitle,
      });
      
      // Update current session if it's the one being renamed
      if (currentSession?.id === sessionId) {
        setCurrentSession(updatedSession);
      }
      
      await refreshSessions();
    } catch (error) {
      console.error('Failed to rename session:', error);
      throw error;
    }
  };

  const clearCurrentSession = () => {
    setCurrentSession(null);
    setCurrentMessages([]);
    localStorage.removeItem('last_session_id');
  };

  const value: SessionContextType = {
    currentSession,
    currentMessages,
    currentProjectId,
    sessions,
    isLoadingSessions,
    createNewSession,
    loadSession,
    deleteSession,
    archiveSession,
    renameSession,
    refreshSessions,
    setProjectId: setCurrentProjectId,
    clearCurrentSession,
  };

  return (
    <SessionContext.Provider value={value}>
      {children}
    </SessionContext.Provider>
  );
};

export const useSession = (): SessionContextType => {
  const context = useContext(SessionContext);
  if (!context) {
    throw new Error('useSession must be used within a SessionProvider');
  }
  return context;
};
