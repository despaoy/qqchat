'use client';

import { useEffect, useState } from 'react';
import { AppLayout } from '@/components/layout/AppLayout';
import { StatCard } from '@/components/dashboard/StatCard';
import { RecentActivity } from '@/components/dashboard/RecentActivity';
import { ActivityChart } from '@/components/dashboard/ActivityChart';
import { MessageSquare, Zap, Clock, Users, BrainCircuit, Send, RefreshCw } from 'lucide-react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Dialog, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle } from '@/components/ui/dialog';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Button } from '@/components/ui/button';
import { Textarea } from '@/components/ui/textarea';
import { api, StatsResponse } from '@/lib/api';
import { LoraModel } from '@/lib/api';

// 创建空的默认数据
const emptyStats: StatsResponse = {
  todayReplies: 0,
  avgResponseTime: 0,
  activeSessions: 0,
  modelLoad: 0,
  cpuUsage: 0,
  gpuMemory: { used: 0, total: 0 },
  memoryUsage: { used: 0, total: 0 },
  diskUsage: { used: 0, total: 0 },
};

export function DashboardClient() {
  const [stats, setStats] = useState<StatsResponse | null>(null);
  const [activeLora, setActiveLora] = useState<LoraModel | null>(null);
  const [loading, setLoading] = useState(true);
  const [testDialogOpen, setTestDialogOpen] = useState(false);
  const [testMessage, setTestMessage] = useState('');
  const [testReply, setTestReply] = useState('');
  const [testLoading, setTestLoading] = useState(false);
  const [restartConfirmOpen, setRestartConfirmOpen] = useState(false);

  const handleTestReply = async () => {
    if (!testMessage.trim()) return;
    try {
      setTestLoading(true);
      setTestReply('');
      const response = await api.generate(testMessage);
      setTestReply(response.reply);
    } catch (error) {
      console.error('Failed to generate reply:', error);
      setTestReply('生成回复失败，请重试');
    } finally {
      setTestLoading(false);
    }
  };

  const handleRestartService = () => {
    alert('服务重启功能需要在服务器端执行，这里仅作演示');
    setRestartConfirmOpen(false);
  };

  const handleSwitchModel = () => {
    alert('切换模型功能需要在设置页面完成');
  };

  const handleManageSessions = () => {
    alert('会话管理功能即将上线');
  };

  useEffect(() => {
    const fetchData = async () => {
      try {
        setLoading(true);
        const [statsData, lorasData] = await Promise.all([
          api.stats.get(),
          api.loras.get('active'),
        ]);
        setStats(statsData);
        setActiveLora(lorasData.loras[0] || null);
      } catch (error) {
        console.error('Failed to fetch dashboard data from API, using empty data:', error);
        setStats(emptyStats);
        setActiveLora(null);
      } finally {
        setLoading(false);
      }
    };

    fetchData();
  }, []);

  return (
    <AppLayout>
      <div className="space-y-6">
        <div>
          <h2 className="text-2xl font-bold tracking-tight">仪表盘</h2>
          <p className="text-muted-foreground">
            欢迎回来！查看您的智能助手运行状态和最新活动。
          </p>
        </div>

        <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
          <StatCard
            title="今日回复数"
            value={loading ? '...' : String(stats?.todayReplies || 0)}
            icon={MessageSquare}
          />
          <StatCard
            title="平均响应时间"
            value={loading ? '...' : `${stats?.avgResponseTime || 0}s`}
            icon={Clock}
          />
          <StatCard
            title="活跃会话"
            value={loading ? '...' : String(stats?.activeSessions || 0)}
            icon={Users}
          />
          <StatCard
            title="模型负载"
            value={loading ? '...' : `${stats?.modelLoad || 0}%`}
            icon={Zap}
          />
        </div>

        <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
          <div className="lg:col-span-2">
            <ActivityChart />
          </div>
          <div>
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <BrainCircuit className="h-5 w-5" />
                  模型状态
                </CardTitle>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="flex items-center justify-between">
                  <span className="text-sm">基座模型</span>
                  <span className="text-sm font-medium">Qwen2.5-7B</span>
                </div>
                <div className="flex items-center justify-between">
                  <span className="text-sm">当前LoRA</span>
                  <span className="text-sm font-medium text-primary">
                    {loading ? '...' : (activeLora?.name || '无')}
                  </span>
                </div>
                <div className="flex items-center justify-between">
                  <span className="text-sm">GPU内存</span>
                  <span className="text-sm font-medium">
                    {loading ? '...' : `${stats?.gpuMemory?.used ?? 0}GB / ${stats?.gpuMemory?.total ?? 0}GB`}
                  </span>
                </div>
                <div className="flex items-center justify-between">
                  <span className="text-sm">上下文窗口</span>
                  <span className="text-sm font-medium">8K</span>
                </div>
                <div className="flex items-center justify-between">
                  <span className="text-sm">生成速度</span>
                  <span className="text-sm font-medium">32 tokens/s</span>
                </div>
              </CardContent>
            </Card>
          </div>
        </div>

        <div className="grid gap-4 md:grid-cols-2">
          <RecentActivity />
          <Card>
            <CardHeader>
              <CardTitle>快捷操作</CardTitle>
            </CardHeader>
            <CardContent className="grid gap-4">
              <div className="grid grid-cols-2 gap-3">
                <button 
                  className="flex flex-col items-center justify-center rounded-lg border p-4 hover:bg-muted transition-colors"
                  onClick={() => setTestDialogOpen(true)}
                >
                  <MessageSquare className="h-6 w-6 mb-2 text-primary" />
                  <span className="text-sm font-medium">测试回复</span>
                </button>
                <button 
                  className="flex flex-col items-center justify-center rounded-lg border p-4 hover:bg-muted transition-colors"
                  onClick={handleSwitchModel}
                >
                  <BrainCircuit className="h-6 w-6 mb-2 text-primary" />
                  <span className="text-sm font-medium">切换模型</span>
                </button>
                <button 
                  className="flex flex-col items-center justify-center rounded-lg border p-4 hover:bg-muted transition-colors"
                  onClick={() => setRestartConfirmOpen(true)}
                >
                  <Zap className="h-6 w-6 mb-2 text-primary" />
                  <span className="text-sm font-medium">重启服务</span>
                </button>
                <button 
                  className="flex flex-col items-center justify-center rounded-lg border p-4 hover:bg-muted transition-colors"
                  onClick={handleManageSessions}
                >
                  <Users className="h-6 w-6 mb-2 text-primary" />
                  <span className="text-sm font-medium">管理会话</span>
                </button>
              </div>
            </CardContent>
          </Card>
        </div>

        <Dialog open={testDialogOpen} onOpenChange={setTestDialogOpen}>
          <DialogContent className="sm:max-w-[500px]">
            <DialogHeader>
              <DialogTitle>测试回复</DialogTitle>
              <DialogDescription>
                输入消息测试机器人回复
              </DialogDescription>
            </DialogHeader>
            <div className="space-y-4">
              <div className="space-y-2">
                <Label htmlFor="testMessage">输入消息</Label>
                <Textarea 
                  id="testMessage" 
                  placeholder="请输入测试消息..."
                  value={testMessage}
                  onChange={(e) => setTestMessage(e.target.value)}
                  className="min-h-[100px]"
                />
              </div>
              <Button 
                onClick={handleTestReply} 
                disabled={testLoading || !testMessage.trim()}
                className="w-full"
              >
                <Send className="mr-2 h-4 w-4" />
                {testLoading ? '生成中...' : '发送'}
              </Button>
              {testReply && (
                <div>
                  <Label className="text-sm font-medium text-muted-foreground">机器人回复</Label>
                  <Card className="mt-2">
                    <CardContent className="pt-4">
                      <p className="whitespace-pre-wrap">{testReply}</p>
                    </CardContent>
                  </Card>
                </div>
              )}
            </div>
            <DialogFooter>
              <Button variant="secondary" onClick={() => {
                setTestDialogOpen(false);
                setTestMessage('');
                setTestReply('');
              }}>
                关闭
              </Button>
            </DialogFooter>
          </DialogContent>
        </Dialog>

        <Dialog open={restartConfirmOpen} onOpenChange={setRestartConfirmOpen}>
          <DialogContent className="sm:max-w-[400px]">
            <DialogHeader>
              <DialogTitle>确认重启服务</DialogTitle>
              <DialogDescription>
                重启服务将中断所有正在进行的对话，确定要继续吗？
              </DialogDescription>
            </DialogHeader>
            <DialogFooter>
              <Button variant="secondary" onClick={() => setRestartConfirmOpen(false)}>
                取消
              </Button>
              <Button onClick={handleRestartService}>
                <RefreshCw className="mr-2 h-4 w-4" />
                确认重启
              </Button>
            </DialogFooter>
          </DialogContent>
        </Dialog>
      </div>
    </AppLayout>
  );
}
