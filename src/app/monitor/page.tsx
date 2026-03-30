import { MonitorClient } from '@/components/monitor/MonitorClient';

export const metadata = {
  title: '系统监控 | QQ智能助手',
  description: '实时监控系统运行状态和资源使用情况',
};

export default function MonitorPage() {
  return <MonitorClient />;
}
