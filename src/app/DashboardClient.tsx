'use client';

import { useState, useEffect, useRef } from 'react';
import { StatCard } from '@/components/dashboard/StatCard';
import { ActivityChart } from '@/components/dashboard/ActivityChart';
import { MessageSquare, Zap, Clock, Users, BrainCircuit, RefreshCw, AlertCircle, Send } from 'lucide-react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Skeleton } from '@/components/ui/skeleton';
import { Dialog, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle, DialogTrigger } from '@/components/ui/dialog';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Textarea } from '@/components/ui/textarea';
import { useStats } from '@/hooks/useStats';
import { useLoras } from '@/hooks/useLoras';
import { useServices } from '@/hooks/useServices';
import { api } from '@/lib/api';

export default function DashboardClient() {
  const { stats, loading: statsLoading, error: statsError, refetch: refetchStats } = useStats();
  const { loras } = useLoras();
  const { services, loading: servicesLoading, error: servicesError, refetch: refetchServices } = useServices();
  const [testMessage, setTestMessage] = useState('');
  const [testReply, setTestReply] = useState<string | null>(null);
  const [testLoading, setTestLoading] = useState(false);
  const [isMounted, setIsMounted] = useState(false);
  
  useEffect(() => {
    setIsMounted(true);
  }, []);

  // 获取当前激活的LoRA
  const activeLora = loras.find(lora => lora.status === 'active');

  const handleTestReply = async () => {
    if (!testMessage.trim()) return;
    
    setTestLoading(true);
    try {
      const response = await api.generateReply({
        message: testMessage,
        sessionType: 'private',
        sessionId: 'test',
        userId: 'test',
        userName: '测试用户'
      });
      setTestReply(response.reply);
    } catch (err) {
      console.error('Failed to test reply:', err);
      setTestReply('测试失败，请稍后重试');
    } finally {
      setTestLoading(false);
    }
  };

  if (statsError) {
    return (
      <div className="flex flex-col items-center justify-center min-h-[400px] space-y-4">
        <AlertCircle className="h-12 w-12 text-destructive" />
        <div className="text-center">
          <h3 className="text-lg font-semibold">加载失败</h3>
          <p className="text-muted-foreground">{statsError}</p>
        </div>
        <Button onClick={refetchStats}>
          <RefreshCw className="mr-2 h-4 w-4" />
          重试
        </Button>
      </div>
    );
  }

  if (!isMounted) {
    return (
      <div className="space-y-6">
        <div className="flex items-center justify-between">
          <div>
            <h2 className="text-2xl font-bold tracking-tight">仪表盘</h2>
            <p className="text-muted-foreground">
              欢迎回来！查看您的智能助手运行状态和最新活动。
            </p>
          </div>
        </div>
        <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
          {[...Array(4)].map((_, i) => (
            <Skeleton key={i} className="h-32 rounded-lg" />
          ))}
        </div>
      </div>
    );
  }
  
  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-2xl font-bold tracking-tight">仪表盘</h2>
          <p className="text-muted-foreground">
            欢迎回来！查看您的智能助手运行状态和最新活动。
          </p>
        </div>
        <Button variant="ghost" size="icon" onClick={() => { refetchStats(); refetchServices(); }} disabled={statsLoading || servicesLoading}>
          <RefreshCw className={`h-4 w-4 ${(statsLoading || servicesLoading) ? 'animate-spin' : ''}`} />
        </Button>
      </div>

      {/* 统计卡片 */}
      <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
        {statsLoading ? (
          <>
            <Skeleton className="h-32 rounded-lg" />
            <Skeleton className="h-32 rounded-lg" />
            <Skeleton className="h-32 rounded-lg" />
            <Skeleton className="h-32 rounded-lg" />
          </>
        ) : (
          <>
            <StatCard
              title="今日回复数"
              value={stats?.todayReplies?.toString() || '0'}
              icon={MessageSquare}
            />
            <StatCard
              title="平均响应时间"
              value={`${stats?.avgResponseTime || 0}s`}
              icon={Clock}
            />
            <StatCard
              title="活跃会话"
              value={stats?.activeSessions?.toString() || '0'}
              icon={Users}
            />
            <StatCard
              title="模型负载"
              value={`${stats?.modelLoad || 0}%`}
              icon={Zap}
            />
          </>
        )}
      </div>

      {/* 图表和模型状态 */}
      <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
        <div className="lg:col-span-2">
          <ActivityChart />
        </div>
        <div>
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <BrainCircuit className="h-5 w-5" />
                系统状态
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              {(statsLoading || servicesLoading) ? (
                <>
                  <Skeleton className="h-4 w-3/4" />
                  <Skeleton className="h-4 w-3/4" />
                  <Skeleton className="h-4 w-3/4" />
                  <Skeleton className="h-4 w-3/4" />
                  <Skeleton className="h-4 w-3/4" />
                </>
              ) : (
                <>
                  {/* 模型信息 */}
                  <div className="pb-3 border-b">
                    <h4 className="text-sm font-semibold mb-2 text-muted-foreground">模型信息</h4>
                    <div className="flex items-center justify-between mb-1">
                      <span className="text-sm">基座模型</span>
                      <span className="text-sm font-medium">Qwen2.5-7B</span>
                    </div>
                    <div className="flex items-center justify-between">
                      <span className="text-sm">当前LoRA</span>
                      <span className="text-sm font-medium text-primary">
                        {activeLora?.name || '默认风格'}
                      </span>
                    </div>
                  </div>
                  
                  {/* 系统资源 */}
                  <div className="pb-3 border-b">
                    <h4 className="text-sm font-semibold mb-2 text-muted-foreground">系统资源</h4>
                    <div className="flex items-center justify-between mb-1">
                      <span className="text-sm">CPU使用率</span>
                      <span className="text-sm font-medium">{stats?.cpuUsage || 0}%</span>
                    </div>
                    <div className="flex items-center justify-between">
                      <span className="text-sm">内存使用</span>
                      <span className="text-sm font-medium">
                        {stats?.memoryUsage?.used || 0}GB / {stats?.memoryUsage?.total || 16}GB
                      </span>
                    </div>
                  </div>
                  
                  {/* 服务状态 */}
                  <div>
                    <h4 className="text-sm font-semibold mb-2 text-muted-foreground">服务状态</h4>
                    {servicesError ? (
                      <div className="text-sm text-destructive">{servicesError}</div>
                    ) : (
                      <div className="space-y-2">
                        {services.map((service, index) => (
                          <div key={index} className="flex items-center justify-between">
                            <span className="text-sm">{service.name}</span>
                            <div className="flex items-center gap-2">
                              <div className={`w-2 h-2 rounded-full ${
                                service.status === 'running' ? 'bg-green-500' : 
                                service.status === 'connecting' ? 'bg-yellow-500' : 'bg-red-500'
                              }`} />
                              <span className={`text-xs font-medium ${
                                service.status === 'running' ? 'text-green-600' : 
                                service.status === 'connecting' ? 'text-yellow-600' : 'text-red-600'
                              }`}>
                                {service.status === 'running' ? '运行中' : 
                                 service.status === 'connecting' ? '连接中' : '已停止'}
                              </span>
                            </div>
                          </div>
                        ))}
                      </div>
                    )}
                  </div>
                </>
              )}
            </CardContent>
          </Card>
        </div>
      </div>

      {/* 快捷操作 */}
      <div className="grid gap-4 md:grid-cols-2">
        <Card>
          <CardHeader>
            <CardTitle>快捷操作</CardTitle>
          </CardHeader>
          <CardContent className="grid gap-4">
            <div className="grid grid-cols-2 gap-3">
              <Dialog>
                <DialogTrigger asChild>
                  <Button variant="ghost" className="flex flex-col items-center justify-center rounded-lg border p-4 h-auto hover:bg-muted transition-colors">
                    <MessageSquare className="h-6 w-6 mb-2 text-primary" />
                    <span className="text-sm font-medium">测试回复</span>
                  </Button>
                </DialogTrigger>
                <DialogContent>
                  <DialogHeader>
                    <DialogTitle>测试机器人回复</DialogTitle>
                    <DialogDescription>
                      输入一条消息来测试机器人的回复功能
                    </DialogDescription>
                  </DialogHeader>
                  <div className="space-y-4 py-4">
                    <div className="space-y-2">
                      <Label htmlFor="test-message">测试消息</Label>
                      <Textarea
                        id="test-message"
                        placeholder="请输入要测试的消息..."
                        value={testMessage}
                        onChange={(e) => setTestMessage(e.target.value)}
                      />
                    </div>
                    {testReply && (
                      <div className="space-y-2">
                        <Label>机器人回复</Label>
                        <Card>
                          <CardContent className="p-4">
                            <p className="text-sm">{testReply}</p>
                          </CardContent>
                        </Card>
                      </div>
                    )}
                  </div>
                  <DialogFooter>
                    <Button variant="secondary" onClick={() => {
                      setTestMessage('');
                      setTestReply(null);
                    }}>
                      重置
                    </Button>
                    <Button onClick={handleTestReply} disabled={testLoading || !testMessage.trim()}>
                      <Send className="mr-2 h-4 w-4" />
                      {testLoading ? '发送中...' : '发送测试'}
                    </Button>
                  </DialogFooter>
                </DialogContent>
              </Dialog>
              <Button variant="ghost" className="flex flex-col items-center justify-center rounded-lg border p-4 h-auto hover:bg-muted transition-colors">
                <BrainCircuit className="h-6 w-6 mb-2 text-primary" />
                <span className="text-sm font-medium">切换模型</span>
              </Button>
              <Button variant="ghost" className="flex flex-col items-center justify-center rounded-lg border p-4 h-auto hover:bg-muted transition-colors">
                <Zap className="h-6 w-6 mb-2 text-primary" />
                <span className="text-sm font-medium">重启服务</span>
              </Button>
              <Button variant="ghost" className="flex flex-col items-center justify-center rounded-lg border p-4 h-auto hover:bg-muted transition-colors">
                <Users className="h-6 w-6 mb-2 text-primary" />
                <span className="text-sm font-medium">管理会话</span>
              </Button>
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
