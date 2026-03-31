import { AppLayout } from '@/components/layout/AppLayout';
import DashboardClient from './DashboardClient';

export const metadata = {
  title: '仪表盘 | QQ智能助手',
  description: 'QQ智能助手管理平台',
};

export default function Dashboard() {
  return (
    <AppLayout>
      <DashboardClient />
    </AppLayout>
  );
}
