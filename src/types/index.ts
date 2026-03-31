export interface MessageRecord {
  id: string;
  sessionType: 'group' | 'private';
  sessionId: string;
  sessionName: string;
  userId: string;
  userName: string;
  userAvatar?: string;
  message: string;
  reply: string;
  modelName: string;
  loraName?: string;
  costTime: number;
  createdAt: string;
}

export interface LoraModel {
  id: string;
  name: string;
  description: string;
  status: 'active' | 'inactive' | 'training';
  size: string;
  trainedSteps: number;
  totalSteps: number;
  createdAt: string;
  style: 'casual' | 'professional' | 'technical' | 'friendly';
}

export interface SystemStats {
  todayReplies: number;
  avgResponseTime: number;
  activeSessions: number;
  modelLoad: number;
  cpuUsage: number;
  gpuMemory: { used: number; total: number };
  memoryUsage: { used: number; total: number };
  diskUsage: { used: number; total: number };
}

export interface ServiceStatus {
  name: string;
  status: 'running' | 'stopped' | 'connecting';
  uptime?: string;
}

export interface ActivityData {
  time: string;
  messages: number;
  replies: number;
}

export interface BotConfig {
  autoReply: boolean;
  groupReply: boolean;
  privateReply: boolean;
  replyDelay: number;
  defaultTemplate?: string;
}

export interface ModelConfig {
  baseModel: string;
  temperature: number;
  maxTokens: number;
  contextWindow: string;
  useKnowledgeBase: boolean;
}
