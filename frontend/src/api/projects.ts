/**
 * Projects API Service
 * Handles project CRUD operations and memory management
 */
import axios from 'axios';

const API_BASE = import.meta.env.VITE_API_BASE_URL || 'https://real-ai-backend.azurewebsites.net';

export interface Project {
  id: string;
  name: string;
  description: string | null;
  session_count: number;
  memory_count: number;
  created_at: string;
  updated_at: string;
}

export interface ProjectMemory {
  id: number;
  key: string;
  value: string;
  approved: boolean;
  source: string;
  created_at: string;
}

export interface ProjectSession {
  id: string;
  title: string;
  message_count: number;
  created_at: string;
  updated_at: string;
}

export interface ProjectDetail extends Project {
  memories: ProjectMemory[];
  sessions: ProjectSession[];
}

export interface CreateProjectPayload {
  name: string;
  description?: string;
}

export interface UpdateProjectPayload {
  name?: string;
  description?: string;
}

export interface UpdateMemoryPayload {
  key?: string;
  value?: string;
  approved?: boolean;
}

export interface CreateMemoryPayload {
  key: string;
  value: string;
}

export const projectsAPI = {
  // Project CRUD
  async createProject(data: CreateProjectPayload): Promise<Project> {
    const response = await axios.post(`${API_BASE}/projects`, data);
    return response.data;
  },

  async listProjects(): Promise<Project[]> {
    const response = await axios.get(`${API_BASE}/projects`);
    return response.data;
  },

  async getProject(projectId: string): Promise<ProjectDetail> {
    const response = await axios.get(`${API_BASE}/projects/${projectId}`);
    return response.data;
  },

  async updateProject(projectId: string, data: UpdateProjectPayload): Promise<Project> {
    const response = await axios.patch(`${API_BASE}/projects/${projectId}`, data);
    return response.data;
  },

  async deleteProject(projectId: string): Promise<void> {
    await axios.delete(`${API_BASE}/projects/${projectId}`);
  },

  // Memory management
  async createMemory(projectId: string, data: CreateMemoryPayload): Promise<ProjectMemory> {
    const response = await axios.post(`${API_BASE}/memory/project/${projectId}`, data);
    return response.data;
  },

  async updateMemory(memoryId: number, data: UpdateMemoryPayload): Promise<ProjectMemory> {
    const response = await axios.patch(`${API_BASE}/memory/project/${memoryId}`, data);
    return response.data;
  },

  async deleteMemory(memoryId: number): Promise<void> {
    await axios.delete(`${API_BASE}/memory/project/${memoryId}`);
  },

  async approveMemory(memoryId: number): Promise<ProjectMemory> {
    const response = await axios.post(`${API_BASE}/memory/project/${memoryId}/approve`);
    return response.data;
  },
};
