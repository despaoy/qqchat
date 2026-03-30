import { HistoryClient } from '@/components/history/HistoryClient';

export const metadata = {
  title: '历史记录 | QQ智能助手',
  description: '查看和管理QQ智能助手的对话历史记录',
};

export default function HistoryPage() {
  return <HistoryClient />;
}
