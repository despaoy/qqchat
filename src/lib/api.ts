// API 客户端服务
// 通过前端 API 路由代理调用后端 FastAPI 服务

const API_BASE_URL = '/api';

// API 响应类型定义
export interface StatsResponse {
  todayReplies: number;
  avgResponseTime: number;
  activeSessions: number;
  modelLoad: number;
  cpuUsage: number;
  gpuMemory: {
    used: number;
    total: number;
  };
  memoryUsage: {
    used: number;
    total: number;
  };
  diskUsage: {
    used: number;
    total: number;
  };
}

export interface Message {
  id: string;
  sessionType: 'group' | 'private';
  sessionId: string;
  sessionName: string;
  userId: string;
  userName: string;
  message: string;
  reply: string;
  modelName: string;
  loraName: string;
  costTime: number;
  createdAt: string;
}

export interface MessagesResponse {
  messages: Message[];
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
  total: number;
}

export interface HealthResponse {
  status: 'healthy' | 'unhealthy';
  timestamp: string;
}

export interface GenerateRequest {
  message: string;
  sessionType?: string;
  sessionId?: string;
  userId?: string;
  userName?: string;
}

export interface GenerateResponse {
  reply: string;
  model: string;
  costTime: number;
}

export interface ActivityData {
  time: string;
  messages: number;
  replies: number;
}

export interface ActivityResponse {
  activity: ActivityData[];
}

export interface ServiceStatus {
  name: string;
  status: 'running' | 'stopped' | 'connecting';
  uptime: string;
}

export interface ServicesResponse {
  services: ServiceStatus[];
}