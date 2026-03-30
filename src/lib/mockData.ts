import type { MessageRecord, LoraModel, SystemStats, ServiceStatus, ActivityData, BotConfig, ModelConfig } from '@/types';

export const mockMessages: MessageRecord[] = [
  {
    id: '1',
    sessionType: 'group',
    sessionId: '123456',
    sessionName: '技术交流群',
    userId: '10001',
    userName: '小明',
    message: '@机器人 你好，能帮我查一下天气吗？',
    reply: '当然可以！今天天气晴朗，气温22-28度，非常适合外出活动。',
    modelName: 'Qwen2.5-7B',
    loraName: '默认风格',
    costTime: 2.1,
    createdAt: new Date(Date.now() - 1000 * 60 * 2).toISOString(),
  },
  {
    id: '2',
    sessionType: 'private',
    sessionId: '10002',
    sessionName: '小红',
    userId: '10002',
    userName: '小红',
    message: '这个功能怎么使用？',
    reply: '请先点击设置按钮，然后选择您需要的选项。如有问题随时问我！',
    modelName: 'Qwen2.5-7B',
    loraName: '默认风格',
    costTime: 1.8,
    createdAt: new Date(Date.now() - 1000 * 60 * 5).toISOString(),
  },
  {
    id: '3',
    sessionType: 'group',
    sessionId: '789012',
    sessionName: '前端开发群',
    userId: '10003',
    userName: '技术群',
    message: '@机器人 解释一下React Hooks',
    reply: 'React Hooks是React 16.8引入的重要功能，让函数组件也能使用状态和其他React特性。常用的Hooks包括：useState（状态管理）、useEffect（副作用处理）、useContext（上下文访问）、useReducer（复杂状态管理）等。',
    modelName: 'Qwen2.5-7B',
    loraName: '技术模式',
    costTime: 3.2,
    createdAt: new Date(Date.now() - 1000 * 60 * 10).toISOString(),
  },
  {
    id: '4',
    sessionType: 'private',
    sessionId: '10004',
    sessionName: '小李',
    userId: '10004',
    userName: '小李',
    message: '谢谢帮助！',
    reply: '不客气，随时为您服务！😊',
    modelName: 'Qwen2.5-7B',
    loraName: '默认风格',
    costTime: 1.5,
    createdAt: new Date(Date.now() - 1000 * 60 * 15).toISOString(),
  },
];

export const mockLoras: LoraModel[] = [
  {
    id: '1',
    name: '默认风格',
    description: '平衡的回复风格，适合大多数场景',
    status: 'active',
    size: '128MB',
    trainedSteps: 5000,
    totalSteps: 5000,
    createdAt: '2024-01-01',
    style: 'friendly',
  },
  {
    id: '2',
    name: '技术模式',
    description: '专业的技术解答风格，适合开发群',
    status: 'inactive',
    size: '156MB',
    trainedSteps: 8000,
    totalSteps: 8000,
    createdAt: '2024-01-05',
    style: 'technical',
  },
  {
    id: '3',
    name: '闲聊模式',
    description: '轻松幽默的聊天风格',
    status: 'inactive',
    size: '96MB',
    trainedSteps: 3000,
    totalSteps: 5000,
    createdAt: '2024-01-10',
    style: 'casual',
  },
];

export const mockSystemStats: SystemStats = {
  todayReplies: 156,
  avgResponseTime: 1.8,
  activeSessions: 28,
  modelLoad: 54,
  cpuUsage: 45,
  gpuMemory: { used: 8.6, total: 16 },
  memoryUsage: { used: 8.2, total: 16 },
  diskUsage: { used: 320, total: 500 },
};

export const mockServices: ServiceStatus[] = [
  { name: 'NoneBot 机器人', status: 'running', uptime: '3天12小时' },
  { name: '模型服务', status: 'running', uptime: '3天12小时' },
  { name: 'Redis 缓存', status: 'running', uptime: '5天8小时' },
  { name: 'MySQL 数据库', status: 'running', uptime: '5天8小时' },
  { name: 'NapCat', status: 'connecting', uptime: '-' },
];

export const mockActivityData: ActivityData[] = [
  { time: '00:00', messages: 3, replies: 2 },
  { time: '04:00', messages: 1, replies: 1 },
  { time: '08:00', messages: 12, replies: 10 },
  { time: '12:00', messages: 18, replies: 15 },
  { time: '16:00', messages: 22, replies: 20 },
  { time: '20:00', messages: 28, replies: 25 },
  { time: '23:00', messages: 12, replies: 10 },
];

export const mockBotConfig: BotConfig = {
  autoReply: true,
  groupReply: true,
  privateReply: true,
  replyDelay: 1,
};

export const mockModelConfig: ModelConfig = {
  baseModel: 'qwen2.5-7b',
  temperature: 0.7,
  maxTokens: 2048,
  contextWindow: '8k',
  useKnowledgeBase: true,
};
