import axios from 'axios';

// Use environment variable or default to relative path (same domain)
const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || (
  window.location.hostname === 'localhost' 
    ? 'http://localhost:8000' 
    : ''  // Empty string means relative to current domain
);

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 120000, // 120 second timeout for probe execution
});

// Request interceptor
api.interceptors.request.use(
  (config) => {
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 422) {
      console.error('Validation Error (422):', JSON.stringify(error.response.data, null, 2));
      console.error('Request payload was:', error.config?.data);
    } else {
      console.error('API Error:', error.response?.data || error.message);
    }
    return Promise.reject(error);
  }
);

// ============================================================================
// TYPES & INTERFACES
// ============================================================================

export interface Message {
  role: 'user' | 'assistant';
  content: string;
  confidence_score?: number;
  analysis?: AnalysisResult;
  temporary?: boolean;  // True if sent in temporary/focus lock mode
}

export interface AnalysisResult {
  confidence_score: number;
  confidence_breakdown: {
    base: number;
    memory_grounding: number;
    overconfidence_penalty: number;
    multi_llm_penalty: number;
    final: number;
  };
  total_signals: number;
  signals_by_type: Record<string, number>;
  probe_summaries: ProbeSummary[];
  overconfidence_detected: boolean;
  memory_grounded: boolean;
  contradictions_found: number;
  overclaims_found: number;
  relevant_context_count: number;
}

export interface ProbeSummary {
  probe_name: string;
  model_used: string;
  execution_time_ms: number;
  signal_count: number;
  success: boolean;
  reasoning_summary: string;
  error_message?: string;
}

export interface Conversation {
  id: number;
  request_id: string;
  timestamp: string;
  model_id: string;
  provider: string;
  query: string;
  answer: string;
  confidence_score: number;
  total_signals: number;
  execution_time_ms: number;
  overconfidence: number;
  assumptions: number;
  counterexamples: number;
  ambiguous_claims: number;
  memory_grounded: boolean;
  probes_enabled: boolean;
  domain?: string;
  temperature: number;
  max_tokens: number;
  session_id?: string;
  project_id?: string;
}

export interface Model {
  model_id: string;
  display_name: string;
  provider: string;
  is_available: boolean;
}

export interface ProbeReport {
  id: number;
  request_id: string;
  probe_name: string;
  model_used: string;
  execution_time_ms: number;
  signal_count: number;
  reasoning_summary: string;
  extracted_signals: Signal[];
  success: boolean;
}

export interface Signal {
  signal_type: string;
  text: string;
  severity: string;
  explanation: string;
}

export interface ProjectMemory {
  id: number;
  fact: string;
  context: string;
  source: string;
  confidence: number;
  created_at: string;
}

export interface TrustMetrics {
  window: string;
  total_conversations: number;
  average_confidence: number;
  total_signals: number;
  high_risk_outputs: number;
}

// ============================================================================
// HEALTH CHECK
// ============================================================================

export const healthAPI = {
  check: async (): Promise<any> => {
    const response = await api.get('/health');
    return response.data;
  },
};

// ============================================================================
// ANALYSIS & CHAT API
// ============================================================================

export const analysisAPI = {
  generateWithProbes: async (data: {
    prompt: string;
    model_id?: string;
    run_probes?: boolean;
    session_id?: string;
    project_id?: number;
    domain?: string;
    temperature?: number;
    max_tokens?: number;
  }): Promise<any> => {
    const payload = {
      prompt: data.prompt,
      model_id: data.model_id || '@cf/openai/gpt-oss-120b',
      run_probes: data.run_probes !== undefined ? data.run_probes : true,
      domain: data.domain || 'general',
      temperature: data.temperature !== undefined ? data.temperature : 0.7,
      max_tokens: data.max_tokens !== undefined ? data.max_tokens : 500,
      session_id: data.session_id,
      project_id: data.project_id,
    };
    console.log('=== REQUEST PAYLOAD ===', payload);
    const response = await api.post('/analysis/generate-with-probes', payload);
    console.log('=== RAW RESPONSE ===', response);
    console.log('=== RESPONSE DATA ===', response.data);
    return response.data;
  },

  getProbeReports: async (requestId: string): Promise<ProbeReport[]> => {
    const response = await api.get(`/analysis/probe-reports/${requestId}`);
    return response.data.reports || [];
  },

  getAnalysisSummary: async (requestId: string): Promise<any> => {
    const response = await api.get(`/analysis/${requestId}/summary`);
    return response.data;
  },

  getProbeExecutionLogs: async (requestId: string): Promise<any> => {
    const response = await api.get(`/analysis/${requestId}/probe-logs`);
    return response.data;
  },
};

// ============================================================================
// LLM API
// ============================================================================

export const llmAPI = {
  getModels: async (): Promise<{ models: Model[]; total: number; available_count: number }> => {
    const response = await api.get('/llm/models');
    return response.data;
  },

  getProviders: async (): Promise<any> => {
    const response = await api.get('/llm/providers');
    return response.data;
  },

  generate: async (data: {
    prompt: string;
    model_id: string;
    provider?: string;
    temperature?: number;
    max_tokens?: number;
    project_id?: number;
    session_id?: string;
    domain?: string;
  }): Promise<any> => {
    const response = await api.post('/llm/generate', data);
    return response.data;
  },

  testProvider: async (providerName: string): Promise<any> => {
    const response = await api.get(`/llm/test/${providerName}`);
    return response.data;
  },
};

// ============================================================================
// QUICK CHAT / TEMPORARY CHAT API (Focus Lock - No Logging)
// ============================================================================

export const quickChatAPI = {
  send: async (data: {
    prompt: string;
    model_id: string;
    temperature?: number;
    max_tokens?: number;
  }): Promise<{
    answer: string;
    model_id: string;
    execution_time_ms: number;
    temporary: boolean;
  }> => {
    const response = await api.post('/quick-chat/send', {
      prompt: data.prompt,
      model_id: data.model_id,
      temperature: data.temperature || 0.7,
      max_tokens: data.max_tokens || 500,
    });
    return response.data;
  },

  getModels: async (): Promise<{ models: Model[]; total: number; mode: string }> => {
    const response = await api.get('/quick-chat/models');
    return response.data;
  },
};

// ============================================================================
// ANALYTICS API
// ============================================================================

export const analyticsAPI = {
  getConversations: async (params?: {
    limit?: number;
    offset?: number;
    sort_by?: string;
    sort_order?: string;
    project_id?: string;
    session_id?: string;
    model_id?: string;
    min_confidence?: number;
    max_confidence?: number;
    start_date?: string;
    end_date?: string;
  }): Promise<{ total: number; limit: number; offset: number; conversations: Conversation[] }> => {
    const response = await api.get('/analytics/conversations', { params });
    return response.data;
  },

  getConversationDetail: async (requestId: string): Promise<any> => {
    const response = await api.get(`/analytics/conversations/${requestId}`);
    return response.data;
  },

  getFilterOptions: async (): Promise<{
    models: string[];
    providers: string[];
    projects: string[];
    domains: string[];
  }> => {
    const response = await api.get('/analytics/filter-options');
    return response.data;
  },

  getOverviewStats: async (days: number = 7, projectId?: string): Promise<any> => {
    const response = await api.get('/analytics/stats/overview', {
      params: { days, project_id: projectId },
    });
    return response.data;
  },

  getModelComparison: async (days: number = 30, projectId?: string): Promise<any> => {
    const response = await api.get('/analytics/stats/model-comparison', {
      params: { days, project_id: projectId },
    });
    return response.data;
  },

  getTrends: async (days: number = 30, projectId?: string): Promise<any> => {
    const response = await api.get('/analytics/stats/trends', {
      params: { days, project_id: projectId },
    });
    return response.data;
  },

  getSignalHeatmap: async (days: number = 30, projectId?: string): Promise<any> => {
    const response = await api.get('/analytics/stats/signal-heatmap', {
      params: { days, project_id: projectId },
    });
    return response.data;
  },

  getConfidenceDistribution: async (days: number = 30, bins: number = 10, projectId?: string): Promise<any> => {
    const response = await api.get('/analytics/stats/confidence-distribution', {
      params: { days, bins, project_id: projectId },
    });
    return response.data;
  },

  exportCSV: async (params?: any): Promise<Blob> => {
    const response = await api.get('/analytics/export/csv', {
      params,
      responseType: 'blob',
    });
    return response.data;
  },
};

// ============================================================================
// TRUST METRICS API
// ============================================================================

export const trustAPI = {
  getMetrics: async (window: string = '30d', modelId?: string, domain?: string): Promise<TrustMetrics> => {
    const response = await api.get('/trust/metrics', {
      params: { window, model_id: modelId, domain },
    });
    return response.data;
  },

  getModelTrust: async (window: string = '30d'): Promise<any[]> => {
    const response = await api.get('/trust/models', { params: { window } });
    return response.data;
  },

  getDomainTrust: async (window: string = '30d'): Promise<any[]> => {
    const response = await api.get('/trust/domains', { params: { window } });
    return response.data;
  },

  getTrustTrends: async (window: string = '30d'): Promise<any> => {
    const response = await api.get('/trust/trends', { params: { window } });
    return response.data;
  },
};

// ============================================================================
// MEMORY API
// ============================================================================

export const memoryAPI = {
  getUserMemory: async (): Promise<any[]> => {
    const response = await api.get('/memory/user');
    return response.data;
  },

  getProjectMemory: async (projectId: string): Promise<ProjectMemory[]> => {
    const response = await api.get(`/memory/project/${projectId}`);
    return response.data;
  },

  getSessionMemory: async (sessionId: string): Promise<any[]> => {
    const response = await api.get(`/memory/session/${sessionId}`);
    return response.data;
  },

  addUserMemory: async (data: { fact: string; context?: string; source?: string }): Promise<any> => {
    const response = await api.post('/memory/user', data);
    return response.data;
  },

  addProjectMemory: async (projectId: string, data: { fact: string; context?: string; source?: string }): Promise<any> => {
    const response = await api.post(`/memory/project/${projectId}`, data);
    return response.data;
  },

  approveUserMemory: async (memoryId: number): Promise<any> => {
    const response = await api.post(`/memory/user/${memoryId}/approve`);
    return response.data;
  },

  deleteUserMemory: async (memoryId: number): Promise<any> => {
    const response = await api.delete(`/memory/user/${memoryId}`);
    return response.data;
  },

  approveProjectMemory: async (memoryId: number): Promise<any> => {
    const response = await api.post(`/memory/project/${memoryId}/approve`);
    return response.data;
  },

  deleteProjectMemory: async (memoryId: number): Promise<any> => {
    const response = await api.delete(`/memory/project/${memoryId}`);
    return response.data;
  },
};

// ============================================================================
// COST ANALYTICS API
// ============================================================================

export const costAPI = {
  getSummary: async (params?: {
    start_date?: string;
    end_date?: string;
    model_id?: string;
    project_id?: string;
  }): Promise<any> => {
    const response = await api.get('/cost/summary', { params });
    return response.data;
  },

  getTrends: async (params?: {
    days?: number;
    granularity?: 'day' | 'week' | 'month';
    model_id?: string;
  }): Promise<any> => {
    const response = await api.get('/cost/trends', { params });
    return response.data;
  },

  getForecast: async (days: number = 30): Promise<any> => {
    const response = await api.get('/cost/forecast', { params: { days } });
    return response.data;
  },

  getPricing: async (): Promise<any[]> => {
    const response = await api.get('/cost/pricing');
    return response.data;
  },
};

// ============================================================================
// EMBEDDINGS API
// ============================================================================

export const embeddingsAPI = {
  storeConversation: async (data: {
    session_id: string;
    turn_number: number;
    user_query: string;
    ai_response: string;
    conversation_id?: string;
  }): Promise<any> => {
    const response = await api.post('/embeddings/store-conversation', data);
    return response.data;
  },

  search: async (data: {
    session_id: string;
    query: string;
    top_k?: number;
    similarity_threshold?: number;
  }): Promise<any> => {
    const response = await api.post('/embeddings/search', data);
    return response.data;
  },

  getSessionStats: async (sessionId: string): Promise<any> => {
    const response = await api.get(`/embeddings/session/${sessionId}/stats`);
    return response.data;
  },
};

// ============================================================================
// CORRECTIONS API
// ============================================================================

export const correctionsAPI = {
  submit: async (data: {
    conversation_id: string;
    correction_type: string;
    corrected_text: string;
    explanation?: string;
  }): Promise<any> => {
    const response = await api.post('/corrections', data);
    return response.data;
  },
};

// ============================================================================
// PROMPT MODE API
// ============================================================================

export const promptModeAPI = {
  get: async (sessionId: string): Promise<any> => {
    const response = await api.get(`/prompt-mode/${sessionId}`);
    return response.data;
  },

  set: async (sessionId: string, data: { mode: string }): Promise<any> => {
    const response = await api.post(`/prompt-mode/${sessionId}`, data);
    return response.data;
  },
};

// ============================================================================
// MEMORY CANDIDATES API
// ============================================================================

export const memoryCandidatesAPI = {
  create: async (data: {
    fact: string;
    context?: string;
    source?: string;
    confidence_score?: number;
    project_id?: string;
  }): Promise<any> => {
    const response = await api.post('/memory-candidates', data);
    return response.data;
  },

  review: async (candidateId: number, data: { approved: boolean; review_notes?: string }): Promise<any> => {
    const response = await api.post(`/memory-candidates/${candidateId}/review`, data);
    return response.data;
  },

  getPending: async (projectId?: string): Promise<any[]> => {
    const response = await api.get('/memory-candidates/pending', {
      params: { project_id: projectId },
    });
    return response.data;
  },
};

// ============================================================================
// USER CONTEXT API (single-user memory management)
// ============================================================================

export interface UserMemory {
  id: string;
  key: string;
  value: string;
  approved: boolean;
  source: string;
  created_at: string;
}

export interface MemorySummary {
  total_memories: number;
  approved_count: number;
  pending_review: number;
  total_conversations: number;
  recent_memories: UserMemory[];
}

export interface MemoryImpact {
  avg_confidence_with_context: number;
  avg_confidence_without_context: number;
  confidence_improvement: number;
  conversations_using_context: number;
  approved_memories: Array<{
    key: string;
    value: string;
    created_at: string;
  }>;
}

export const userContextAPI = {
  getSummary: async (): Promise<MemorySummary> => {
    const response = await api.get('/user-context/summary');
    return response.data;
  },

  getMemories: async (filter: 'all' | 'approved' | 'pending' = 'all', limit = 100, offset = 0): Promise<{ total: number; filter: string; memories: UserMemory[] }> => {
    const response = await api.get('/user-context/memories', {
      params: { filter, limit, offset },
    });
    return response.data;
  },

  approveMemory: async (memoryId: string): Promise<{ success: boolean; memory: UserMemory }> => {
    const response = await api.put(`/user-context/memories/${memoryId}/approve`);
    return response.data;
  },

  deleteMemory: async (memoryId: string): Promise<{ success: boolean; message: string }> => {
    const response = await api.delete(`/user-context/memories/${memoryId}`);
    return response.data;
  },

  updateMemory: async (memoryId: string, key: string, value: string): Promise<{ success: boolean; memory: UserMemory }> => {
    const response = await api.put(`/user-context/memories/${memoryId}`, { key, value });
    return response.data;
  },

  getImpact: async (): Promise<MemoryImpact> => {
    const response = await api.get('/user-context/impact');
    return response.data;
  },
};

// Legacy compatibility
export const chatAPI = {
  sendMessage: analysisAPI.generateWithProbes,
  getModels: llmAPI.getModels,
};

export default api;
