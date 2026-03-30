import { SettingsClient } from '@/components/settings/SettingsClient';

export const metadata = {
  title: '设置 | QQ智能助手',
  description: '配置您的智能助手和系统参数',
};

export default function SettingsPage() {
  return <SettingsClient />;
}
