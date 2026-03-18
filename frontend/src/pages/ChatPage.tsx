import React, { useState, useEffect, useRef } from 'react';
import { useSearchParams } from 'react-router-dom';
import { Send, ChevronDown, Plus } from 'lucide-react';
import { analysisAPI, llmAPI, quickChatAPI } from '../services/api';
import type { Message, Model } from '../services/api';
import HallucinationWarning from '../components/HallucinationWarning';
import ReportModal from '../components/ReportModal';
import { useTemporaryChat } from '../contexts/TemporaryChatContext';
import { useSession } from '../contexts/SessionContext';

const ChatPage: React.FC = () => {
  const [searchParams] = useSearchParams();
  const { isTemporaryMode } = useTemporaryChat();
  const { currentSession, currentMessages, createNewSession, loadSession, refreshSessions } = useSession();
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [pendingSessionId, setPendingSessionId] = useState<string | null>(null);
  const [selectedModel, setSelectedModel] = useState('@cf/meta/llama-3.3-70b-instruct-fp8-fast');
  const [showModelDropdown, setShowModelDropdown] = useState(false);
  const [showAddCustomLLM, setShowAddCustomLLM] = useState(false);
  const [showReportModal, setShowReportModal] = useState(false);
  const [selectedRequestId, setSelectedRequestId] = useState<string | null>(null);
  const [availableModels, setAvailableModels] = useState<Model[]>([]);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  // Handle URL parameters for session loading and initial message
  useEffect(() => {
    const sessionId = searchParams.get('session');
    const initialMessage = searchParams.get('initialMessage');
    
    if (sessionId && sessionId !== currentSession?.id) {
      loadSession(sessionId).catch(console.error);
    }
    
    if (initialMessage && input === '') {
      setInput(decodeURIComponent(initialMessage));
    }
  }, [searchParams]);

  // Load session messages when session changes
  useEffect(() => {
    if (currentSession && currentMessages.length > 0) {
      // Convert session messages to Message format
      const loadedMessages: Message[] = [];
      currentMessages.forEach((msg) => {
        loadedMessages.push({
          role: 'user',
          content: msg.user_query,
        });
        loadedMessages.push({
          role: 'assistant',
          content: msg.ai_answer,
          confidence_score: msg.confidence_score || undefined,
        });
      });
      setMessages(loadedMessages);
    } else if (!currentSession && !isTemporaryMode) {
      // Create new session if none exists and not in temporary mode
      createNewSession();
    }
  }, [currentSession, currentMessages]);

  useEffect(() => {
    loadAvailableModels();
  }, []);

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  const loadAvailableModels = async () => {
    try {
      const response = await llmAPI.getModels();
      setAvailableModels(response.models.filter(m => m.is_available));
      // Set first available model as default if current selection is invalid
      if (response.models.length > 0) {
        const firstAvailable = response.models.find(m => m.is_available);
        if (firstAvailable) {
          setSelectedModel(firstAvailable.model_id);
        }
      }
    } catch (error) {
      console.error('Failed to load models:', error);
    }
  };

  const handleSend = async () => {
    if (!input.trim() || loading) return;

    const userMessage: Message = {
      role: 'user',
      content: input,
    };

    setMessages((prev) => [...prev, userMessage]);
    const userInput = input; // Save input before clearing
    setInput('');
    setLoading(true);

    try {
      // Use quick chat API when in temporary mode (no logging)
      if (isTemporaryMode) {
        const response = await quickChatAPI.send({
          prompt: userInput,
          model_id: selectedModel,
          temperature: 0.7,
          max_tokens: 500,
        });

        const assistantMessage: Message = {
          role: 'assistant',
          content: response.answer,
          temporary: true,
        };

        setMessages((prev) => [...prev, assistantMessage]);
      } else {
        // Determine session ID - use current session or create a new one
        let sessionId = currentSession?.id || pendingSessionId;
        
        // If no session exists, generate a new session ID
        if (!sessionId) {
          sessionId = `session-${Date.now()}`;
          setPendingSessionId(sessionId);
        }

        // Use normal analysis API with probes and logging
        const response = await analysisAPI.generateWithProbes({
          prompt: userInput,
          model_id: selectedModel,
          session_id: sessionId,
          run_probes: true,
        });

        console.log('=== BACKEND RESPONSE ===');
        console.log('Full response:', response);
        console.log('Answer:', response.answer);
        console.log('Answer type:', typeof response.answer);
        console.log('Analysis:', response.analysis);
        console.log('Confidence:', response.analysis?.confidence_score);

        const assistantMessage: Message = {
          role: 'assistant',
          content: response.answer,
          confidence_score: response.analysis?.confidence_score,
          analysis: response.analysis,
        };

        console.log('=== ASSISTANT MESSAGE ===');
        console.log('Message:', assistantMessage);
        console.log('Content:', assistantMessage.content);

        setMessages((prev) => [...prev, assistantMessage]);
        
        // Store request ID for report modal
        if (response.request_id) {
          setSelectedRequestId(response.request_id);
        }

        // ✅ FIX 1: If we used a pending session (first message), load it now
        if (pendingSessionId && !currentSession) {
          console.log('Loading newly created session:', pendingSessionId);
          try {
            await loadSession(pendingSessionId);
            setPendingSessionId(null);
          } catch (error) {
            console.error('Failed to load new session:', error);
          }
        }

        // ✅ FIX 2: Refresh sessions list to update sidebar
        await refreshSessions();
      }
    } catch (error: any) {
      console.error('Chat error:', error);
      
      // Handle validation errors (422) specially
      let errorContent = 'Failed to get response. Please make sure the backend is running on http://localhost:8000';
      
      if (error.response?.status === 422 && error.response?.data?.detail) {
        // Pydantic validation error
        const validationErrors = Array.isArray(error.response.data.detail)
          ? error.response.data.detail
          : [error.response.data.detail];
        
        errorContent = 'Validation Error:\n' + validationErrors
          .map((err: any) => `- ${err.loc?.join('.')}: ${err.msg}`)
          .join('\n');
      } else if (error.response?.data?.detail) {
        errorContent = typeof error.response.data.detail === 'string'
          ? error.response.data.detail
          : JSON.stringify(error.response.data.detail);
      } else if (error.message) {
        errorContent = error.message;
      }
      
      const errorMessage: Message = {
        role: 'assistant',
        content: errorContent,
      };
      setMessages((prev) => [...prev, errorMessage]);
    } finally {
      setLoading(false);
    }
  };

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  const handleCopy = (content: string) => {
    navigator.clipboard.writeText(content);
  };

  const handleOpenReport = () => {
    setShowReportModal(true);
  };

  const getGreeting = () => {
    const hour = new Date().getHours();
    if (hour < 12) return 'Good Morning';
    if (hour < 18) return 'Good Afternoon';
    return 'Good Evening';
  };

  return (
    <div className="flex flex-col h-full bg-dark-300">
      {/* Header - only show when there are messages */}
      {messages.length > 0 && (
        <div className="border-b border-gray-800 p-4 flex justify-between items-center">
          <h1 className="text-xl font-semibold text-white absolute left-1/2 transform -translate-x-1/2">Real-AI</h1>
          <div className="w-10"></div> {/* Spacer for centering */}
        </div>
      )}

      {/* Messages Area */}
      <div className="flex-1 overflow-y-auto p-6">
        {messages.length === 0 ? (
          <div className="flex flex-col items-center justify-center h-full -mt-20">
            <div className="text-center mb-12">
              <p className="text-2xl">
                <span className="text-primary">{getGreeting().split(' ')[0]}</span>
                <span className="text-white"> {getGreeting().split(' ')[1]}, User</span>
              </p>
            </div>
            
            {/* Input Area - Centered when no messages */}
            <div className="w-full max-w-3xl">
              <div className="bg-dark-200 rounded-lg border border-gray-700 focus-within:border-primary transition-colors">
                <textarea
                  value={input}
                  onChange={(e) => setInput(e.target.value)}
                  onKeyPress={handleKeyPress}
                  placeholder="Message Real-AI..."
                  className="w-full bg-transparent text-white p-4 resize-none outline-none"
                  rows={3}
                />
                <div className="flex items-center justify-between p-4 pt-0">
                  <div className="flex items-center gap-2">
                    <button className="p-2 text-gray-400 hover:text-white transition-colors">
                      <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15.172 7l-6.586 6.586a2 2 0 102.828 2.828l6.414-6.586a4 4 0 00-5.656-5.656l-6.415 6.585a6 6 0 108.486 8.486L20.5 13" />
                      </svg>
                    </button>
                    <button
                      onClick={() => setShowAddCustomLLM(!showAddCustomLLM)}
                      className="p-2 text-gray-400 hover:text-white transition-colors"
                    >
                      <Plus size={20} />
                    </button>
                  </div>
                  <div className="flex items-center gap-3">
                    <div className="relative">
                      <button
                        onClick={() => setShowModelDropdown(!showModelDropdown)}
                        className="flex items-center gap-2 px-3 py-2 bg-dark-300 rounded-lg hover:bg-dark-100 transition-colors text-sm"
                      >
                        <span className="text-gray-300">
                          {availableModels.find(m => m.model_id === selectedModel)?.display_name || selectedModel}
                        </span>
                        <ChevronDown size={16} className="text-gray-400" />
                      </button>
                      {showModelDropdown && (
                        <div className="absolute bottom-full mb-2 right-0 w-80 bg-dark-200 rounded-lg border border-gray-700 shadow-xl max-h-96 overflow-y-auto z-50">
                          {availableModels.map((model) => (
                            <button
                              key={model.model_id}
                              onClick={() => {
                                setSelectedModel(model.model_id);
                                setShowModelDropdown(false);
                              }}
                              className={`w-full text-left px-4 py-3 hover:bg-dark-100 transition-colors border-b border-gray-700 last:border-b-0 ${selectedModel === model.model_id ? 'bg-dark-100' : ''}`}
                            >
                              <div className="flex items-center justify-between">
                                <div className="flex-1">
                                  <div className="font-medium text-white text-sm">{model.display_name}</div>
                                  <div className="text-xs text-gray-400 mt-1">{model.provider}</div>
                                </div>
                              </div>
                            </button>
                          ))}
                        </div>
                      )}
                    </div>
                    <button
                      onClick={handleSend}
                      disabled={!input.trim() || loading}
                      className="p-2 bg-primary text-white rounded-lg hover:bg-purple-600 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
                    >
                      <Send size={20} />
                    </button>
                  </div>
                </div>
              </div>
            </div>
          </div>
        ) : (
          <div className="max-w-4xl mx-auto space-y-6">
            {messages.map((message, index) => {
              console.log(`Rendering message ${index}:`, message);
              return (
              <div
                key={index}
                className={`flex ${message.role === 'user' ? 'justify-end' : 'justify-start'}`}
              >
                <div
                  className={`max-w-3xl rounded-lg p-4 ${
                    message.role === 'user'
                      ? 'bg-primary text-white'
                      : 'bg-dark-200 text-gray-100'
                  }`}
                >
                  {/* Show answer text prominently */}
                  {message.role === 'assistant' && message.content && (
                    <div className="mb-3">
                      {message.temporary && (
                        <div className="flex items-center gap-2 mb-2 text-xs text-gray-400">
                          <span>🔒</span>
                          <span>Temporary • Not logged</span>
                        </div>
                      )}
                      <p className="text-base text-white leading-relaxed whitespace-pre-wrap">
                        {message.content}
                      </p>
                    </div>
                  )}
                  
                  {/* User messages */}
                  {message.role === 'user' && (
                    <p className="whitespace-pre-wrap">{message.content}</p>
                  )}
                  
                  {/* Hallucination Warning with Confidence - Only show in normal mode */}
                  {message.role === 'assistant' && !message.temporary && message.confidence_score !== undefined && (
                    <HallucinationWarning
                      confidence={message.confidence_score}
                      analysis={message.analysis}
                      onCopy={() => handleCopy(message.content)}
                      onReport={() => handleOpenReport()}
                    />
                  )}
                </div>
              </div>
            )})}
            {loading && (
              <div className="flex justify-start">
                <div className="bg-dark-200 rounded-lg p-4">
                  <div className="flex space-x-2">
                    <div className="w-2 h-2 bg-gray-500 rounded-full animate-bounce"></div>
                    <div className="w-2 h-2 bg-gray-500 rounded-full animate-bounce delay-100"></div>
                    <div className="w-2 h-2 bg-gray-500 rounded-full animate-bounce delay-200"></div>
                  </div>
                </div>
              </div>
            )}
            <div ref={messagesEndRef} />
          </div>
        )}
      </div>

      {/* Input Area - Only show when there are messages */}
      {messages.length > 0 && (
        <div className="border-t border-gray-800 p-6">
          <div className="max-w-4xl mx-auto">
            <div className="bg-dark-200 rounded-lg border border-gray-700 focus-within:border-primary transition-colors">
              <textarea
                value={input}
                onChange={(e) => setInput(e.target.value)}
                onKeyPress={handleKeyPress}
                placeholder="Message Real-AI..."
                className="w-full bg-transparent text-white p-4 resize-none outline-none"
                rows={3}
              />
            <div className="flex items-center justify-between p-4 pt-0">
              <div className="flex items-center gap-2">
                <button className="p-2 text-gray-400 hover:text-white transition-colors">
                  <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15.172 7l-6.586 6.586a2 2 0 102.828 2.828l6.414-6.586a4 4 0 00-5.656-5.656l-6.415 6.585a6 6 0 108.486 8.486L20.5 13" />
                  </svg>
                </button>
                <button 
                  onClick={() => setShowAddCustomLLM(true)}
                  className="p-2 text-gray-400 hover:text-white transition-colors"
                >
                  <Plus size={20} />
                </button>
              </div>
              <div className="flex items-center gap-3">
                {/* Model Selector */}
                <div className="relative">
                  <button
                    onClick={() => setShowModelDropdown(!showModelDropdown)}
                    className="flex items-center gap-2 px-4 py-2 bg-dark-100 text-gray-300 text-sm rounded-lg hover:bg-dark-300 transition-colors"
                  >
                    <span>{availableModels.find(m => m.model_id === selectedModel)?.display_name || 'SELECT MODEL'}</span>
                    <ChevronDown size={16} />
                  </button>
                  {showModelDropdown && availableModels.length > 0 && (
                    <div className="absolute bottom-full mb-2 right-0 w-56 bg-dark-100 rounded-lg border border-gray-700 shadow-xl z-10 max-h-96 overflow-y-auto">
                      {availableModels.map((model) => (
                        <button
                          key={model.model_id}
                          onClick={() => {
                            setSelectedModel(model.model_id);
                            setShowModelDropdown(false);
                          }}
                          className={`w-full text-left px-4 py-3 hover:bg-dark-200 transition-colors first:rounded-t-lg last:rounded-b-lg ${
                            selectedModel === model.model_id ? 'bg-dark-200 text-white' : 'text-gray-300'
                          }`}
                        >
                          <div className="font-medium">{model.display_name}</div>
                          <div className="text-xs text-gray-500">{model.provider}</div>
                        </button>
                      ))}
                    </div>
                  )}
                </div>

                {/* Send Button */}
                <button
                  onClick={handleSend}
                  disabled={!input.trim() || loading}
                  className="p-3 bg-primary text-white rounded-lg hover:bg-purple-600 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
                >
                  <Send size={20} />
                </button>
              </div>
            </div>
            </div>
          </div>
        </div>
      )}

      {/* Add Custom LLM Modal */}
      {showAddCustomLLM && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
          <div className="bg-dark-200 rounded-lg p-6 w-full max-w-md border border-gray-700">
            <h2 className="text-xl font-semibold text-white mb-4">Add Custom LLM</h2>
            <div className="space-y-4">
              <div>
                <label className="block text-sm text-gray-400 mb-2">MODEL NAME</label>
                <input
                  type="text"
                  placeholder="e.g. MyLocalLlama-7B"
                  className="w-full bg-dark-300 border border-gray-700 rounded-lg px-4 py-2 text-white outline-none focus:border-primary"
                />
              </div>
              <div>
                <label className="block text-sm text-gray-400 mb-2">API DOMAIN</label>
                <input
                  type="text"
                  placeholder="https://api.yourdomain.com/v1"
                  className="w-full bg-dark-300 border border-gray-700 rounded-lg px-4 py-2 text-white outline-none focus:border-primary"
                />
              </div>
              <button className="w-full bg-white text-dark-300 font-medium py-3 rounded-lg hover:bg-gray-100 transition-colors">
                Connect Model
              </button>
            </div>
            <button
              onClick={() => setShowAddCustomLLM(false)}
              className="absolute top-4 right-4 text-gray-400 hover:text-white"
            >
              ✕
            </button>
          </div>
        </div>
      )}

      {/* Report Modal */}
      {showReportModal && selectedRequestId && (
        <ReportModal
          requestId={selectedRequestId}
          onClose={() => setShowReportModal(false)}
        />
      )}
    </div>
  );
};

export default ChatPage;
