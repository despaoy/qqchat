'use client';

import { useEffect, useState } from 'react';
import { AppLayout } from '@/components/layout/AppLayout';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Activity, Server, Cpu, HardDrive, Wifi, Zap } from 'lucide-react';
import { Progress } from '@/components/ui/progress';
import { api, StatsResponse, ServicesResponse, NetworkStatusResponse } from '@/lib/api';
import { mockSystemStats, mockServices } from '@/lib/mockData';

export function MonitorClient() {
  const [stats, setStats] = useState<StatsResponse | null>(null);
  const [services, setServices] = useState<ServicesResponse['services']>([]);
  const [networkStatus, setNetworkStatus] = useState<NetworkStatusResponse | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchData = async () => {
      try {
        setLoading(true);
        const [statsData, servicesData, networkData] = await Promise.all([
          api.stats.get(),
          api.stats.getServices(),
          api.stats.getNetwork(),
        ]);
        setStats(statsData);
        setServices(servicesData.services);
        setNetworkStatus(networkData);
      } catch (error) {
        console.error('Failed to fetch monitor data from API, using mock data:', error);
        setStats(mockSystemStats as unknown as StatsResponse);
        setServices(mockServices as unknown as ServicesResponse['services']);
        setNetworkStatus(null);
      } finally {
        setLoading(false);
      }
    };

    fetchData();
  }, []);

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'running':
        return 'bg-green-500';
      case 'connecting':
        return 'bg-yellow-500';
      default:
        return 'bg-red-500';
    }
  };

  const getStatusText = (status: string) => {
    switch (status) {
      case 'running':
        return '运行中';
      case 'connecting':
        return '连接中';
      default:
        return '已停止';
    }
  };

  const getStatusTextColor = (status: string) => {
    switch (status) {
      case 'running':
        return 'text-green-600';
      case 'connecting':
        return 'text-yellow-600';
      default:
        return 'text-red-600';
    }
  };

  return (
    <AppLayout>
      <div className="space-y-6">
        <div>
          <h2 className="text-2xl font-bold tracking-tight">系统监控</h2>
          <p className="text-muted-foreground">实时监控系统运行状态和资源使用情况</p>
        </div>

        <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
          <Card>
            <CardHeader className="flex flex-row items-center justify-between pb-2">
              <CardTitle className="text-sm font-medium">CPU 使用率</CardTitle>
              <Cpu className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">
                {loading ? '...' : `${stats?.cpuUsage || 0}%`}
              </div>
              <Progress value={stats?.cpuUsage || 0} className="mt-2" />
            </CardContent>
          </Card>
          <Card>
            <CardHeader className="flex flex-row items-center justify-between pb-2">
              <CardTitle className="text-sm font-medium">GPU 内存</CardTitle>
              <Zap className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">
                {loading ? '...' : `${stats?.gpuMemory?.used ?? 0}GB / ${stats?.gpuMemory?.total ?? 0}GB`}
              </div>
              <Progress 
                value={loading ? 0 : (stats?.gpuMemory?.used || 0) / (stats?.gpuMemory?.total || 1) * 100} 
                className="mt-2" 
              />
            </CardContent>
          </Card>
          <Card>
            <CardHeader className="flex flex-row items-center justify-between pb-2">
              <CardTitle className="text-sm font-medium">内存使用</CardTitle>
              <Server className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">
                {loading ? '...' : `${stats?.memoryUsage?.used ?? 0}GB / ${stats?.memoryUsage?.total ?? 0}GB`}
              </div>
              <Progress 
                value={loading ? 0 : (stats?.memoryUsage?.used || 0) / (stats?.memoryUsage?.total || 1) * 100} 
                className="mt-2" 
              />
            </CardContent>
          </Card>
          <Card>
            <CardHeader className="flex flex-row items-center justify-between pb-2">
              <CardTitle className="text-sm font-medium">磁盘空间</CardTitle>
              <HardDrive className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">
                {loading ? '...' : `${stats?.diskUsage?.used ?? 0}GB / ${stats?.diskUsage?.total ?? 0}GB`}
              </div>
              <Progress 
                value={loading ? 0 : (stats?.diskUsage?.used || 0) / (stats?.diskUsage?.total || 1) * 100} 
                className="mt-2" 
              />
            </CardContent>
          </Card>
        </div>

        <div className="grid gap-4 md:grid-cols-2">
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <Activity className="h-5 w-5" />
                服务状态
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              {loading ? (
                <div className="flex items-center justify-center py-4 text-muted-foreground">
                  加载中...
                </div>
              ) : (
                services.map((service, index) => (
                  <div key={index} className="flex items-center justify-between">
                    <div className="flex items-center gap-2">
                      <div className={`h-2 w-2 rounded-full ${getStatusColor(service.status)} ${service.status === 'running' ? 'animate-pulse' : ''}`} />
                      <span>{service.name}</span>
                    </div>
                    <span className={`text-sm ${getStatusTextColor(service.status)}`}>
                      {getStatusText(service.status)}
                    </span>
                  </div>
                ))
              )}
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <Wifi className="h-5 w-5" />
                网络状态
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="flex items-center justify-between">
                <span className="text-muted-foreground">WebSocket 连接</span>
                <span className="text-sm">
                  {loading ? '...' : (networkStatus?.websocketConnected ? '已连接' : '未连接')}
                </span>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-muted-foreground">延迟</span>
                <span className="text-sm">
                  {loading ? '...' : `${networkStatus?.latency || 0}ms`}
                </span>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-muted-foreground">今日消息数</span>
                <span className="text-sm">
                  {loading ? '...' : String(networkStatus?.todayMessages || stats?.todayReplies || 0)}
                </span>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-muted-foreground">API 成功率</span>
                <span className="text-sm">
                  {loading ? '...' : `${networkStatus?.apiSuccessRate || 0}%`}
                </span>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-muted-foreground">平均响应时间</span>
                <span className="text-sm">
                  {loading ? '...' : `${stats?.avgResponseTime || 0}s`}
                </span>
              </div>
            </CardContent>
          </Card>
        </div>
      </div>
    </AppLayout>
  );
}
