/**
 * Sessions API Client
 * Manages chat session CRUD operations
 */

export interface ChatSession {
  id: string;
  title: string;
  message_count: number;
  project_id: string | null;
  created_at: string;
  updated_at: string;
  last_message_at: string | null;
  context_strategy: string;
  max_context_messages: number;
  is_archived: boolean;
  is_temporary: boolean;
}

export interface ConversationMessage {
  request_id: string;
  turn_number: number | null;
  user_query: string;
  ai_answer: string;
  confidence_score: number | null;
  created_at: string | null;
  model_id: string;
}

export interface SessionWithMessages {
  session: ChatSession;
  messages: ConversationMessage[];
}

export interface CreateSessionRequest {
  title?: string;
  is_temporary?: boolean;
  project_id?: string | null;
  context_strategy?: string;
  max_context_messages?: number;
}

export interface UpdateSessionRequest {
  title?: string;
  context_strategy?: string;
  max_context_messages?: number;
}

class SessionsAPI {
  private baseURL: string;

  constructor() {
    this.baseURL = import.meta.env.VITE_API_URL || 'http://localhost:8000';
  }

  /**
   * Create a new chat session
   */
  async createSession(data: CreateSessionRequest = {}): Promise<ChatSession> {
    const response = await fetch(`${this.baseURL}/sessions/`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        title: data.title || 'New Conversation',
        is_temporary: data.is_temporary || false,
        context_strategy: data.context_strategy || 'rolling',
        max_context_messages: data.max_context_messages || 10,
      }),
    });

    if (!response.ok) {
      throw new Error(`Failed to create session: ${response.statusText}`);
    }

    return response.json();
  }

  /**
   * List all sessions
   */
  async listSessions(
    limit: number = 50,
    includeArchived: boolean = false,
    includeTemporary: boolean = false
  ): Promise<ChatSession[]> {
    const params = new URLSearchParams({
      limit: limit.toString(),
      include_archived: includeArchived.toString(),
      include_temporary: includeTemporary.toString(),
    });

    const response = await fetch(`${this.baseURL}/sessions/?${params}`);

    if (!response.ok) {
      throw new Error(`Failed to list sessions: ${response.statusText}`);
    }

    return response.json();
  }

  /**
   * Get a specific session with all its messages
   */
  async getSession(sessionId: string): Promise<SessionWithMessages> {
    const response = await fetch(`${this.baseURL}/sessions/${sessionId}`);

    if (!response.ok) {
      if (response.status === 404) {
        throw new Error('Session not found');
      }
      throw new Error(`Failed to get session: ${response.statusText}`);
    }

    return response.json();
  }

  /**
   * Update session metadata
   */
  async updateSession(
    sessionId: string,
    data: UpdateSessionRequest
  ): Promise<ChatSession> {
    const response = await fetch(`${this.baseURL}/sessions/${sessionId}`, {
      method: 'PATCH',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(data),
    });

    if (!response.ok) {
      throw new Error(`Failed to update session: ${response.statusText}`);
    }

    return response.json();
  }

  /**
   * Delete a session permanently
   */
  async deleteSession(sessionId: string): Promise<void> {
    const response = await fetch(`${this.baseURL}/sessions/${sessionId}`, {
      method: 'DELETE',
    });

    if (!response.ok) {
      throw new Error(`Failed to delete session: ${response.statusText}`);
    }
  }

  /**
   * Archive a session (soft delete)
   */
  async archiveSession(sessionId: string): Promise<void> {
    const response = await fetch(`${this.baseURL}/sessions/${sessionId}/archive`, {
      method: 'POST',
    });

    if (!response.ok) {
      throw new Error(`Failed to archive session: ${response.statusText}`);
    }
  }

  /**
   * Get session statistics
   */
  async getSessionStats(sessionId: string): Promise<any> {
    const response = await fetch(`${this.baseURL}/sessions/${sessionId}/stats`);

    if (!response.ok) {
      throw new Error(`Failed to get session stats: ${response.statusText}`);
    }

    return response.json();
  }
}

export const sessionsAPI = new SessionsAPI();
