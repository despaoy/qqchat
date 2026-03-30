'use client';

import { useState, useEffect, useCallback } from 'react';
import { AppLayout } from '@/components/layout/AppLayout';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Input } from '@/components/ui/input';
import { Button } from '@/components/ui/button';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select';
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '@/components/ui/table';
import { Badge } from '@/components/ui/badge';
import { Search, Download, Filter, Eye, Calendar, User, X } from 'lucide-react';
import { Avatar, AvatarFallback, AvatarImage } from '@/components/ui/avatar';
import { Dialog, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle } from '@/components/ui/dialog';
import { Label } from '@/components/ui/label';
import { api, MessageRecord } from '@/lib/api';
import { mockMessages } from '@/lib/mockData';

function formatTimestamp(dateString: string): string {
  const date = new Date(dateString);
  return date.toLocaleString('zh-CN');
}

export function HistoryClient() {
  const [searchTerm, setSearchTerm] = useState('');
  const [sessionType, setSessionType] = useState('all');
  const [selectedLora, setSelectedLora] = useState('all');
  const [messages, setMessages] = useState<MessageRecord[]>([]);
  const [loading, setLoading] = useState(true);
  const [selectedMessage, setSelectedMessage] = useState<MessageRecord | null>(null);
  const [detailDialogOpen, setDetailDialogOpen] = useState(false);
  const [filterDialogOpen, setFilterDialogOpen] = useState(false);
  const [dateRange, setDateRange] = useState({ start: '', end: '' });

  const fetchMessages = useCallback(async () => {
    try {
      setLoading(true);
      const data = await api.messages.get({
        search: searchTerm || undefined,
        sessionType: sessionType === 'all' ? undefined : sessionType,
        lora: selectedLora === 'all' ? undefined : selectedLora,
      });
      setMessages(data.messages);
    } catch (error) {
      console.error('Failed to fetch messages from API, using mock data:', error);
      setMessages(mockMessages as unknown as MessageRecord[]);
    } finally {
      setLoading(false);
    }
  }, [searchTerm, sessionType, selectedLora]);

  useEffect(() => {
    fetchMessages();
  }, [fetchMessages]);

  const handleViewDetail = (message: MessageRecord) => {
    setSelectedMessage(message);
    setDetailDialogOpen(true);
  };

  const handleExport = () => {
    if (messages.length === 0) {
      alert('没有数据可导出');
      return;
    }
    const csvContent = [
      ['时间', '用户', '会话', '消息', '回复', '模型', 'LoRA', '耗时'].join(','),
      ...messages.map(m => [
        formatTimestamp(m.createdAt),
        m.userName,
        m.sessionName,
        `"${m.message.replace(/"/g, '""')}"`,
        `"${m.reply.replace(/"/g, '""')}"`,
        m.modelName,
        m.loraName || '',
        m.costTime
      ].join(','))
    ].join('\n');
    
    const blob = new Blob(['\ufeff' + csvContent], { type: 'text/csv;charset=utf-8;' });
    const url = URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    link.setAttribute('download', `历史记录_${new Date().toISOString().split('T')[0]}.csv`);
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
  };

  const handleMoreFilter = () => {
    setFilterDialogOpen(true);
  };

  return (
    <AppLayout>
      <div className="space-y-6">
        <div>
          <h2 className="text-2xl font-bold tracking-tight">历史记录</h2>
          <p className="text-muted-foreground">查看和管理所有对话历史记录</p>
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
                  <SelectItem value="默认风格">默认风格</SelectItem>
                  <SelectItem value="技术模式">技术模式</SelectItem>
                  <SelectItem value="闲聊模式">闲聊模式</SelectItem>
                </SelectContent>
              </Select>
              <Button variant="secondary" onClick={handleMoreFilter}>
                <Filter className="mr-2 h-4 w-4" />
                更多筛选
              </Button>
              <Button onClick={handleExport}>
                <Download className="mr-2 h-4 w-4" />
                导出数据
              </Button>
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>对话记录</CardTitle>
          </CardHeader>
          <CardContent>
            {loading ? (
              <div className="flex items-center justify-center py-8 text-muted-foreground">
                加载中...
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
                  {messages.map((item) => (
                    <TableRow key={item.id}>
                      <TableCell className="text-sm text-muted-foreground">
                        <div className="flex items-center gap-1">
                          <Calendar className="h-3 w-3" />
                          {formatTimestamp(item.createdAt)}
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
                        <Button variant="ghost" size="icon" onClick={() => handleViewDetail(item)}>
                          <Eye className="h-4 w-4" />
                        </Button>
                      </TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            )}
          </CardContent>
        </Card>

        <Dialog open={detailDialogOpen} onOpenChange={setDetailDialogOpen}>
          <DialogContent className="sm:max-w-[600px]">
            <DialogHeader>
              <DialogTitle>对话详情</DialogTitle>
              <DialogDescription>
                {selectedMessage && formatTimestamp(selectedMessage.createdAt)}
              </DialogDescription>
            </DialogHeader>
            {selectedMessage && (
              <div className="space-y-4">
                <div className="grid grid-cols-2 gap-4">
                  <div>
                    <p className="text-sm font-medium text-muted-foreground">用户</p>
                    <p className="font-medium">{selectedMessage.userName}</p>
                  </div>
                  <div>
                    <p className="text-sm font-medium text-muted-foreground">会话</p>
                    <p className="font-medium">{selectedMessage.sessionName}</p>
                  </div>
                  <div>
                    <p className="text-sm font-medium text-muted-foreground">模型</p>
                    <p className="font-medium">{selectedMessage.modelName}</p>
                  </div>
                  <div>
                    <p className="text-sm font-medium text-muted-foreground">LoRA</p>
                    <p className="font-medium">{selectedMessage.loraName || '无'}</p>
                  </div>
                  <div>
                    <p className="text-sm font-medium text-muted-foreground">耗时</p>
                    <p className="font-medium">{selectedMessage.costTime}s</p>
                  </div>
                </div>
                <div>
                  <p className="text-sm font-medium text-muted-foreground mb-2">用户消息</p>
                  <Card>
                    <CardContent className="pt-4">
                      <p className="whitespace-pre-wrap">{selectedMessage.message}</p>
                    </CardContent>
                  </Card>
                </div>
                <div>
                  <p className="text-sm font-medium text-muted-foreground mb-2">助手回复</p>
                  <Card>
                    <CardContent className="pt-4">
                      <p className="whitespace-pre-wrap">{selectedMessage.reply}</p>
                    </CardContent>
                  </Card>
                </div>
              </div>
            )}
            <DialogFooter>
              <Button onClick={() => setDetailDialogOpen(false)}>关闭</Button>
            </DialogFooter>
          </DialogContent>
        </Dialog>

        <Dialog open={filterDialogOpen} onOpenChange={setFilterDialogOpen}>
          <DialogContent className="sm:max-w-[400px]">
            <DialogHeader>
              <DialogTitle>更多筛选</DialogTitle>
              <DialogDescription>
                高级筛选选项
              </DialogDescription>
            </DialogHeader>
            <div className="space-y-4">
              <div className="space-y-2">
                <Label htmlFor="startDate">开始日期</Label>
                <Input 
                  id="startDate" 
                  type="date" 
                  value={dateRange.start}
                  onChange={(e) => setDateRange(prev => ({ ...prev, start: e.target.value }))}
                />
              </div>
              <div className="space-y-2">
                <Label htmlFor="endDate">结束日期</Label>
                <Input 
                  id="endDate" 
                  type="date" 
                  value={dateRange.end}
                  onChange={(e) => setDateRange(prev => ({ ...prev, end: e.target.value }))}
                />
              </div>
            </div>
            <DialogFooter>
              <Button variant="secondary" onClick={() => {
                setDateRange({ start: '', end: '' });
                setFilterDialogOpen(false);
              }}>
                重置
              </Button>
              <Button onClick={() => setFilterDialogOpen(false)}>应用</Button>
            </DialogFooter>
          </DialogContent>
        </Dialog>
      </div>
    </AppLayout>
  );
}
