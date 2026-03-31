'use client';

import { useState, useMemo } from 'react';
import { AppLayout } from '@/components/layout/AppLayout';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Input } from '@/components/ui/input';
import { Button } from '@/components/ui/button';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select';
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '@/components/ui/table';
import { Badge } from '@/components/ui/badge';
import { Search, Download, Filter, Eye, Calendar, User, RefreshCw, AlertCircle } from 'lucide-react';
import { Avatar, AvatarFallback, AvatarImage } from '@/components/ui/avatar';
import { Skeleton } from '@/components/ui/skeleton';
import { useMessages } from '@/hooks/useMessages';
import { format } from 'date-fns';

export default function HistoryPage() {
  const [searchTerm, setSearchTerm] = useState('');
  const [sessionType, setSessionType] = useState('all');
  const [selectedLora, setSelectedLora] = useState('all');
  const { messages, loading, error, refetch } = useMessages(50, 0);

  // 过滤消息
  const filteredMessages = useMemo(() => {
    return messages.filter(msg => {
      const matchesSearch = !searchTerm || 
        msg.message.toLowerCase().includes(searchTerm.toLowerCase()) ||
        msg.reply.toLowerCase().includes(searchTerm.toLowerCase());
      
      const matchesType = sessionType === 'all' || msg.sessionType === sessionType;
      
      const matchesLora = selectedLora === 'all' || 
        msg.loraName.includes(selectedLora);
      
      return matchesSearch && matchesType && matchesLora;
    });
  }, [messages, searchTerm, sessionType, selectedLora]);

  if (error) {
    return (
      <AppLayout>
        <div className="flex flex-col items-center justify-center min-h-[400px] space-y-4">
          <AlertCircle className="h-12 w-12 text-destructive" />
          <div className="text-center">
            <h3 className="text-lg font-semibold">加载失败</h3>
            <p className="text-muted-foreground">{error}</p>
          </div>
          <Button onClick={refetch}>
            <RefreshCw className="mr-2 h-4 w-4" />
            重试
          </Button>
        </div>
      </AppLayout>
    );
  }

  return (
    <AppLayout>
      <div className="space-y-6">
        <div className="flex items-center justify-between">
          <div>
            <h2 className="text-2xl font-bold tracking-tight">历史记录</h2>
            <p className="text-muted-foreground">查看和管理所有对话历史记录</p>
          </div>
          <Button variant="ghost" size="icon" onClick={refetch} disabled={loading}>
            <RefreshCw className={`h-4 w-4 ${loading ? 'animate-spin' : ''}`} />
          </Button>
        </div>

        <Card>
          <CardHeader>
            <CardTitle>筛选条件</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="flex flex-col gap-4 md:flex-row">
              <div className="flex-1">
                <div className="relative">
                  <Search className="absolute left-2 top-2.5 h-4 w-4 text-muted-foreground" />
                  <Input
                    placeholder="搜索消息内容..."
                    value={searchTerm}
                    onChange={(e) => setSearchTerm(e.target.value)}
                    className="pl-8"
                  />
                </div>
              </div>
              <Select value={sessionType} onValueChange={setSessionType}>
                <SelectTrigger className="w-[180px]">
                  <SelectValue placeholder="会话类型" />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="all">全部</SelectItem>
                  <SelectItem value="group">群聊</SelectItem>
                  <SelectItem value="private">私聊</SelectItem>
                </SelectContent>
              </Select>
              <Select value={selectedLora} onValueChange={setSelectedLora}>
                <SelectTrigger className="w-[180px]">
                  <SelectValue placeholder="LoRA风格" />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="all">全部风格</SelectItem>
                  <SelectItem value="默认">默认风格</SelectItem>
                  <SelectItem value="技术">技术模式</SelectItem>
                  <SelectItem value="闲聊">闲聊模式</SelectItem>
                </SelectContent>
              </Select>
              <Button variant="secondary">
                <Filter className="mr-2 h-4 w-4" />
                更多筛选
              </Button>
              <Button>
                <Download className="mr-2 h-4 w-4" />
                导出数据
              </Button>
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between">
            <CardTitle>对话记录</CardTitle>
            <span className="text-sm text-muted-foreground">
              共 {filteredMessages.length} 条记录
            </span>
          </CardHeader>
          <CardContent>
            {loading ? (
              <div className="space-y-4">
                {[1, 2, 3, 4, 5].map((i) => (
                  <div key={i} className="flex items-center gap-4">
                    <Skeleton className="h-8 w-8 rounded-full" />
                    <div className="flex-1 space-y-2">
                      <Skeleton className="h-4 w-3/4" />
                      <Skeleton className="h-4 w-1/2" />
                    </div>
                  </div>
                ))}
              </div>
            ) : (
              <Table>
                <TableHeader>
                  <TableRow>
                    <TableHead>时间</TableHead>
                    <TableHead>用户</TableHead>
                    <TableHead>会话</TableHead>
                    <TableHead>消息预览</TableHead>
                    <TableHead>模型</TableHead>
                    <TableHead>耗时</TableHead>
                    <TableHead>操作</TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {filteredMessages.length === 0 ? (
                    <TableRow>
                      <TableCell colSpan={7} className="h-24 text-center">
                        <div className="text-muted-foreground">暂无记录</div>
                      </TableCell>
                    </TableRow>
                  ) : (
                    filteredMessages.map((item) => (
                      <TableRow key={item.id}>
                        <TableCell className="text-sm text-muted-foreground">
                          <div className="flex items-center gap-1">
                            <Calendar className="h-3 w-3" />
                            {format(new Date(item.createdAt), 'yyyy-MM-dd HH:mm:ss')}
                          </div>
                        </TableCell>
                        <TableCell>
                          <div className="flex items-center gap-2">
                            <Avatar className="h-8 w-8">
                              <AvatarImage src="" />
                              <AvatarFallback>{item.userName[0]}</AvatarFallback>
                            </Avatar>
                            <span className="font-medium">{item.userName}</span>
                          </div>
                        </TableCell>
                        <TableCell>
                          <Badge variant={item.sessionType === 'group' ? 'default' : 'secondary'}>
                            {item.sessionType === 'group' ? '群聊' : '私聊'}
                          </Badge>
                          <div className="text-sm text-muted-foreground mt-1">{item.sessionName}</div>
                        </TableCell>
                        <TableCell className="max-w-[200px]">
                          <p className="truncate text-sm">{item.message}</p>
                        </TableCell>
                        <TableCell>
                          <div className="text-sm">{item.modelName}</div>
                          <div className="text-xs text-muted-foreground">{item.loraName}</div>
                        </TableCell>
                        <TableCell className="text-sm">{item.costTime}s</TableCell>
                        <TableCell>
                          <Button variant="ghost" size="icon">
                            <Eye className="h-4 w-4" />
                          </Button>
                        </TableCell>
                      </TableRow>
                    ))
                  )}
                </TableBody>
              </Table>
            )}
          </CardContent>
        </Card>
      </div>
    </AppLayout>
  );
}
