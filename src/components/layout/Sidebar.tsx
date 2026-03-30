'use client';

import { useState, useEffect } from 'react';
import { Home, MessageSquare, Settings, BrainCircuit, Activity, Database, Bot } from 'lucide-react';
import Link from 'next/link';
import { usePathname } from 'next/navigation';
import { cn } from '@/lib/utils';

const navigation = [
  { name: '仪表盘', href: '/', icon: Home },
  { name: '历史记录', href: '/history', icon: MessageSquare },
  { name: 'LoRA管理', href: '/lora', icon: BrainCircuit },
  { name: '系统监控', href: '/monitor', icon: Activity },
  { name: '知识库', href: '/knowledge', icon: Database },
  { name: '设置', href: '/settings', icon: Settings },
];

export function Sidebar() {
  const pathname = usePathname();
  const [mounted, setMounted] = useState(false);

  useEffect(() => {
    setMounted(true);
  }, []);

  return (
    <div className="flex h-full w-64 flex-col border-r bg-sidebar">
      <div className="flex h-16 items-center border-b px-6">
        <div className="flex items-center gap-3">
          <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-primary">
            <Bot className="h-5 w-5 text-primary-foreground" />
          </div>
          <span className="text-lg font-semibold">QQ 智能助手</span>
        </div>
      </div>
      <nav className="flex-1 space-y-1 px-3 py-4">
        {navigation.map((item) => {
          const Icon = item.icon;
          const isActive = pathname === item.href;
          return (
            <Link
              key={item.name}
              href={item.href}
              className={cn(
                'flex items-center gap-3 rounded-lg px-3 py-2 text-sm font-medium transition-colors',
                isActive
                  ? 'bg-sidebar-accent text-sidebar-accent-foreground'
                  : 'text-sidebar-foreground hover:bg-sidebar-accent/50'
              )}
            >
              <Icon className="h-5 w-5" />
              {item.name}
            </Link>
          );
        })}
      </nav>
      <div className="border-t p-4">
        <div className="rounded-lg bg-muted/50 p-4">
          <div className="flex items-center gap-2 text-sm font-medium">
            <div className="h-2 w-2 rounded-full bg-green-500 animate-pulse" />
            <span>系统运行中</span>
          </div>
          {mounted && (
            <p className="mt-1 text-xs text-muted-foreground">
              最后检查: {new Date().toLocaleTimeString()}
            </p>
          )}
        </div>
      </div>
    </div>
  );
}
