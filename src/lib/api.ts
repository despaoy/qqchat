const API_BASE_URL = 'http://localhost:8080/api';

export interface StatsResponse {
  todayReplies: number;
  avgResponseTime: number;
  activeSessions: number;
  modelLoad: number;
  cpuUsage: number;
  gpuMemory: { used: number; total: number };
  memoryUsage: { used: number; total: number };
  diskUsage: { used: number; total: number };
}

export interface ActivityResponse {
  activity: Array<{
    time: string;
    messages: number;
    replies: number;
  }>;
}

export interface ServicesResponse {
  services: Array<{
    name: string;
    status: string;
    uptime: string;
  }>;
}

export interface NetworkStatusResponse {
  websocketConnected: boolean;
  latency: number;
  todayMessages: number;
  apiSuccessRate: number;
  avgResponseTime: number;
}

export interface MessageRecord {
  id: string;
  sessionType: 'group' | 'private';
  sessionId: string;
  sessionName: string;
  userId: string;
  userName: string;
  message: string;
  reply: string;
  modelName: string;
  loraName?: string;
  costTime: number;
  createdAt: string;
}

export interface MessagesResponse {
  messages: MessageRecord[];
  total: number;
}

export interface LoraModel {
  id: string;
  name: string;
  description: string;
  status: 'active' | 'inactive';
  style: string;
  size: string;
  trainedSteps: number;
  totalSteps: number;
  createdAt: string;
}

export interface LorasResponse {
  loras: LoraModel[];
}

export interface Config {
  botName: string;
  language: string;
  timezone: string;
  autoReply: boolean;
  groupReply: boolean;
  privateReply: boolean;
  replyDelay: number;
  defaultReplyTemplate: string;
  modelProvider: string;
  baseModel: string;
  temperature: number;
  maxTokens: number;
  contextWindow: string;
  useKnowledgeBase: boolean;
  errorAlerts: boolean;
  dailyStats: boolean;
  anomalyDetection: boolean;
  sensitiveWordFilter: boolean;
  contentModeration: boolean;
  adminQQs: string;
}

export interface KnowledgeDocument {
  id: string;
  title: string;
  description: string;
  category: string;
  type: 'document' | 'link' | 'text';
  fileName?: string;
  fileSize?: string;
  content?: string;
  url?: string;
  vectorCount: number;
  retrievalCount: number;
  createdAt: string;
  updatedAt: string;
}

export interface KnowledgeCategory {
  id: string;
  name: string;
  description: string;
  documentCount: number;
  icon: string;
}

export interface KnowledgeStatsResponse {
  totalDocuments: number;
  totalVectors: number;
  totalRetrievals: number;
  todayRetrievals: number;
  categories: KnowledgeCategory[];
}

export interface KnowledgeDocumentsResponse {
  documents: KnowledgeDocument[];
  total: number;
}

export interface ConfigResponse {
  config: Config;
}

export interface GenerateResponse {
  reply: string;
  model: string;
  costTime: number;
}

async function apiRequest<T>(
  endpoint: string,
  options: RequestInit = {}
): Promise<T> {
  const url = `${API_BASE_URL}${endpoint}`;
  const response = await fetch(url, {
    headers: {
      'Content-Type': 'application/json',
      ...options.headers,
    },
    ...options,
  });

  if (!response.ok) {
    throw new Error(`API Error: ${response.status} ${response.statusText}`);
  }

  return response.json();
}

export const api = {
  stats: {
    get: () => apiRequest<StatsResponse>('/stats'),
    getActivity: () => apiRequest<ActivityResponse>('/stats/activity'),
    getServices: () => apiRequest<ServicesResponse>('/stats/services'),
    getNetwork: () => apiRequest<NetworkStatusResponse>('/stats/network'),
  },

  messages: {
    get: (params?: {
      search?: string;
      sessionType?: string;
      lora?: string;
      limit?: number;
      offset?: number;
    }) => {
      const searchParams = new URLSearchParams();
      if (params) {
        Object.entries(params).forEach(([key, value]) => {
          if (value !== undefined) {
            searchParams.append(key, value.toString());
          }
        });
      }
      const queryString = searchParams.toString();
      return apiRequest<MessagesResponse>(
        `/messages${queryString ? `?${queryString}` : ''}`
      );
    },
  },

  loras: {
    get: (status?: string) => {
      const params = status ? `?status=${status}` : '';
      return apiRequest<LorasResponse>(`/loras${params}`);
    },
    updateStatus: (loraId: string, status: 'active' | 'inactive') =>
      apiRequest<{ success: boolean; message: string; lora: LoraModel }>(
        `/loras/${loraId}/status`,
        {
          method: 'PUT',
          body: JSON.stringify({ status }),
        }
      ),
  },

  config: {
    get: () => apiRequest<ConfigResponse>('/config'),
    update: (config: Partial<Config>) =>
      apiRequest<{ success: boolean; message: string; config: Config }>(
        '/config',
        {
          method: 'PUT',
          body: JSON.stringify(config),
        }
      ),
  },

  generate: (message: string, sessionType?: string, sessionId?: string, userId?: string, userName?: string) =>
    apiRequest<GenerateResponse>('/generate', {
      method: 'POST',
      body: JSON.stringify({ message, sessionType, sessionId, userId, userName }),
    }),

  knowledge: {
    getStats: () => apiRequest<KnowledgeStatsResponse>('/knowledge/stats'),
    getDocuments: (params?: {
      category?: string;
      search?: string;
      limit?: number;
      offset?: number;
    }) => {
      const searchParams = new URLSearchParams();
      if (params) {
        Object.entries(params).forEach(([key, value]) => {
          if (value !== undefined) {
            searchParams.append(key, value.toString());
          }
        });
      }
      const queryString = searchParams.toString();
      return apiRequest<KnowledgeDocumentsResponse>(
        `/knowledge/documents${queryString ? `?${queryString}` : ''}`
      );
    },
    uploadDocument: (file: File) => {
      const formData = new FormData();
      formData.append('file', file);
      return apiRequest<{ success: boolean; message: string; document: KnowledgeDocument }>('/knowledge/documents', {
        method: 'POST',
        body: formData,
        headers: {},
      });
    },
    addLink: (url: string, title: string, description: string, category: string) =>
      apiRequest<{ success: boolean; message: string; document: KnowledgeDocument }>('/knowledge/documents/link', {
        method: 'POST',
        body: JSON.stringify({ url, title, description, category }),
      }),
    addText: (title: string, content: string, description: string, category: string) =>
      apiRequest<{ success: boolean; message: string; document: KnowledgeDocument }>('/knowledge/documents/text', {
        method: 'POST',
        body: JSON.stringify({ title, content, description, category }),
      }),
    deleteDocument: (id: string) =>
      apiRequest<{ success: boolean; message: string }>(`/knowledge/documents/${id}`, {
        method: 'DELETE',
      }),
  },
};
