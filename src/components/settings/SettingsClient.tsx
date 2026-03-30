'use client';

import { useState, useEffect } from 'react';
import { AppLayout } from '@/components/layout/AppLayout';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Switch } from '@/components/ui/switch';
import { Textarea } from '@/components/ui/textarea';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select';
import { Settings, Bot, Database, Bell, Shield, Save } from 'lucide-react';
import { api, Config } from '@/lib/api';
import { mockBotConfig, mockModelConfig } from '@/lib/mockData';

export function SettingsClient() {
  const [config, setConfig] = useState<Partial<Config>>({});
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);

  useEffect(() => {
    const fetchConfig = async () => {
      try {
        setLoading(true);
        const data = await api.config.get();
        setConfig(data.config);
      } catch (error) {
        console.error('Failed to fetch config from API, using mock data:', error);
        setConfig({ 
          botName: 'QQ智能助手',
          language: 'zh-CN',
          timezone: 'Asia/Shanghai',
          autoReply: true,
          groupReply: true,
          privateReply: true,
          replyDelay: 1,
          defaultReplyTemplate: '',
          modelProvider: 'mock',
          baseModel: 'qwen2.5-7b',
          temperature: 0.7,
          maxTokens: 2048,
          contextWindow: '8k',
          useKnowledgeBase: false,
          errorAlerts: true,
          dailyStats: true,
          anomalyDetection: false,
          sensitiveWordFilter: true,
          contentModeration: true,
          adminQQs: ''
        });
      } finally {
        setLoading(false);
      }
    };

    fetchConfig();
  }, []);

  const handleSave = async () => {
    try {
      setSaving(true);
      await api.config.update(config);
      alert('设置保存成功！');
    } catch (error) {
      console.error('Failed to save config:', error);
      alert('保存失败，请重试');
    } finally {
      setSaving(false);
    }
  };

  const updateConfig = (key: keyof Config, value: any) => {
    setConfig(prev => ({ ...prev, [key]: value }));
  };

  if (loading) {
    return (
      <AppLayout>
        <div className="flex items-center justify-center h-full py-8">
          <div className="text-muted-foreground">加载中...</div>
        </div>
      </AppLayout>
    );
  }

  return (
    <AppLayout>
      <div className="space-y-6">
        <div>
          <h2 className="text-2xl font-bold tracking-tight">设置</h2>
          <p className="text-muted-foreground">配置您的智能助手和系统参数</p>
        </div>

        <Tabs defaultValue="general" className="space-y-4">
          <TabsList>
            <TabsTrigger value="general" className="flex items-center gap-2">
              <Settings className="h-4 w-4" />
              通用设置
            </TabsTrigger>
            <TabsTrigger value="bot" className="flex items-center gap-2">
              <Bot className="h-4 w-4" />
              机器人设置
            </TabsTrigger>
            <TabsTrigger value="model" className="flex items-center gap-2">
              <Database className="h-4 w-4" />
              模型设置
            </TabsTrigger>
            <TabsTrigger value="notifications" className="flex items-center gap-2">
              <Bell className="h-4 w-4" />
              通知设置
            </TabsTrigger>
            <TabsTrigger value="security" className="flex items-center gap-2">
              <Shield className="h-4 w-4" />
              安全设置
            </TabsTrigger>
          </TabsList>

          <TabsContent value="general" className="space-y-4">
            <Card>
              <CardHeader>
                <CardTitle>基本信息</CardTitle>
                <CardDescription>配置系统的基本信息</CardDescription>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="space-y-2">
                  <Label htmlFor="system-name">系统名称</Label>
                  <Input 
                    id="system-name" 
                    value={config.botName || ''}
                    onChange={(e) => updateConfig('botName', e.target.value)}
                  />
                </div>
                <div className="space-y-2">
                  <Label htmlFor="language">语言</Label>
                  <Select 
                    value={config.language || 'zh-CN'}
                    onValueChange={(value) => updateConfig('language', value)}
                  >
                    <SelectTrigger>
                      <SelectValue placeholder="选择语言" />
                    </SelectTrigger>
                    <SelectContent>
                      <SelectItem value="zh-CN">简体中文</SelectItem>
                      <SelectItem value="zh-TW">繁体中文</SelectItem>
                      <SelectItem value="en">English</SelectItem>
                    </SelectContent>
                  </Select>
                </div>
                <div className="space-y-2">
                  <Label htmlFor="timezone">时区</Label>
                  <Select 
                    value={config.timezone || 'Asia/Shanghai'}
                    onValueChange={(value) => updateConfig('timezone', value)}
                  >
                    <SelectTrigger>
                      <SelectValue placeholder="选择时区" />
                    </SelectTrigger>
                    <SelectContent>
                      <SelectItem value="Asia/Shanghai">中国标准时间 (UTC+8)</SelectItem>
                      <SelectItem value="Asia/Tokyo">日本标准时间 (UTC+9)</SelectItem>
                      <SelectItem value="America/New_York">东部时间 (UTC-5)</SelectItem>
                    </SelectContent>
                  </Select>
                </div>
              </CardContent>
            </Card>
          </TabsContent>

          <TabsContent value="bot" className="space-y-4">
            <Card>
              <CardHeader>
                <CardTitle>机器人配置</CardTitle>
                <CardDescription>配置QQ机器人的行为参数</CardDescription>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="flex items-center justify-between">
                  <div>
                    <Label>自动回复</Label>
                    <p className="text-sm text-muted-foreground">启用后会自动回复@消息</p>
                  </div>
                  <Switch 
                    checked={config.autoReply || false}
                    onCheckedChange={(checked) => updateConfig('autoReply', checked)}
                  />
                </div>
                <div className="flex items-center justify-between">
                  <div>
                    <Label>群聊回复</Label>
                    <p className="text-sm text-muted-foreground">在群聊中回复@消息</p>
                  </div>
                  <Switch 
                    checked={config.groupReply || false}
                    onCheckedChange={(checked) => updateConfig('groupReply', checked)}
                  />
                </div>
                <div className="flex items-center justify-between">
                  <div>
                    <Label>私聊回复</Label>
                    <p className="text-sm text-muted-foreground">在私聊中回复消息</p>
                  </div>
                  <Switch 
                    checked={config.privateReply || false}
                    onCheckedChange={(checked) => updateConfig('privateReply', checked)}
                  />
                </div>
                <div className="space-y-2">
                  <Label>回复延迟 (秒)</Label>
                  <Input 
                    type="number" 
                    value={config.replyDelay || 1}
                    min={0} 
                    max={10} 
                    onChange={(e) => updateConfig('replyDelay', parseFloat(e.target.value))}
                  />
                  <p className="text-sm text-muted-foreground">模拟真人打字的延迟时间</p>
                </div>
                <div className="space-y-2">
                  <Label>默认回复模板</Label>
                  <Textarea 
                    placeholder="设置默认的回复模板..."
                    value={config.defaultReplyTemplate || ''}
                    onChange={(e) => updateConfig('defaultReplyTemplate', e.target.value)}
                  />
                </div>
              </CardContent>
            </Card>
          </TabsContent>

          <TabsContent value="model" className="space-y-4">
            <Card>
              <CardHeader>
                <CardTitle>模型配置</CardTitle>
                <CardDescription>配置大语言模型参数</CardDescription>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="space-y-2">
                  <Label>基座模型</Label>
                  <Select 
                    value={config.baseModel || 'qwen2.5-7b'}
                    onValueChange={(value) => updateConfig('baseModel', value)}
                  >
                    <SelectTrigger>
                      <SelectValue placeholder="选择模型" />
                    </SelectTrigger>
                    <SelectContent>
                      <SelectItem value="qwen2.5-7b">Qwen2.5-7B</SelectItem>
                      <SelectItem value="deepseek-v2">DeepSeek-V2</SelectItem>
                      <SelectItem value="llama3-8b">Llama3-8B</SelectItem>
                    </SelectContent>
                  </Select>
                </div>
                <div className="space-y-2">
                  <Label>温度 (Temperature)</Label>
                  <Input 
                    type="number" 
                    value={config.temperature || 0.7}
                    min={0} 
                    max={2} 
                    step={0.1} 
                    onChange={(e) => updateConfig('temperature', parseFloat(e.target.value))}
                  />
                  <p className="text-sm text-muted-foreground">越高越随机，越低越确定</p>
                </div>
                <div className="space-y-2">
                  <Label>最大生成长度</Label>
                  <Input 
                    type="number" 
                    value={config.maxTokens || 2048}
                    min={256} 
                    max={8192} 
                    step={256}
                    onChange={(e) => updateConfig('maxTokens', parseInt(e.target.value))}
                  />
                </div>
                <div className="space-y-2">
                  <Label>上下文窗口</Label>
                  <Select 
                    value={config.contextWindow || '8k'}
                    onValueChange={(value) => updateConfig('contextWindow', value)}
                  >
                    <SelectTrigger>
                      <SelectValue placeholder="选择上下文窗口大小" />
                    </SelectTrigger>
                    <SelectContent>
                      <SelectItem value="4k">4K tokens</SelectItem>
                      <SelectItem value="8k">8K tokens</SelectItem>
                      <SelectItem value="16k">16K tokens</SelectItem>
                      <SelectItem value="32k">32K tokens</SelectItem>
                    </SelectContent>
                  </Select>
                </div>
                <div className="flex items-center justify-between">
                  <div>
                    <Label>使用知识库检索</Label>
                    <p className="text-sm text-muted-foreground">回复前先检索相关知识</p>
                  </div>
                  <Switch 
                    checked={config.useKnowledgeBase || false}
                    onCheckedChange={(checked) => updateConfig('useKnowledgeBase', checked)}
                  />
                </div>
              </CardContent>
            </Card>
          </TabsContent>

          <TabsContent value="notifications" className="space-y-4">
            <Card>
              <CardHeader>
                <CardTitle>通知配置</CardTitle>
                <CardDescription>配置系统通知和告警</CardDescription>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="flex items-center justify-between">
                  <div>
                    <Label>错误告警</Label>
                    <p className="text-sm text-muted-foreground">系统出错时发送通知</p>
                  </div>
                  <Switch 
                    checked={config.errorAlerts || false}
                    onCheckedChange={(checked) => updateConfig('errorAlerts', checked)}
                  />
                </div>
                <div className="flex items-center justify-between">
                  <div>
                    <Label>每日统计</Label>
                    <p className="text-sm text-muted-foreground">每日发送运行统计报告</p>
                  </div>
                  <Switch 
                    checked={config.dailyStats || false}
                    onCheckedChange={(checked) => updateConfig('dailyStats', checked)}
                  />
                </div>
                <div className="flex items-center justify-between">
                  <div>
                    <Label>异常检测</Label>
                    <p className="text-sm text-muted-foreground">检测到异常行为时告警</p>
                  </div>
                  <Switch 
                    checked={config.anomalyDetection || false}
                    onCheckedChange={(checked) => updateConfig('anomalyDetection', checked)}
                  />
                </div>
              </CardContent>
            </Card>
          </TabsContent>

          <TabsContent value="security" className="space-y-4">
            <Card>
              <CardHeader>
                <CardTitle>安全配置</CardTitle>
                <CardDescription>配置内容安全和权限管理</CardDescription>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="flex items-center justify-between">
                  <div>
                    <Label>敏感词过滤</Label>
                    <p className="text-sm text-muted-foreground">过滤输入和输出中的敏感内容</p>
                  </div>
                  <Switch 
                    checked={config.sensitiveWordFilter || false}
                    onCheckedChange={(checked) => updateConfig('sensitiveWordFilter', checked)}
                  />
                </div>
                <div className="flex items-center justify-between">
                  <div>
                    <Label>内容审核</Label>
                    <p className="text-sm text-muted-foreground">对生成内容进行安全审核</p>
                  </div>
                  <Switch 
                    checked={config.contentModeration || false}
                    onCheckedChange={(checked) => updateConfig('contentModeration', checked)}
                  />
                </div>
                <div className="space-y-2">
                  <Label>管理员QQ号</Label>
                  <Textarea 
                    placeholder="输入管理员QQ号，每行一个"
                    value={config.adminQQs || ''}
                    onChange={(e) => updateConfig('adminQQs', e.target.value)}
                  />
                  <p className="text-sm text-muted-foreground">管理员可以通过私聊控制机器人</p>
                </div>
              </CardContent>
            </Card>
          </TabsContent>
        </Tabs>

        <div className="flex justify-end">
          <Button onClick={handleSave} disabled={saving}>
            <Save className="mr-2 h-4 w-4" />
            {saving ? '保存中...' : '保存设置'}
          </Button>
        </div>
      </div>
    </AppLayout>
  );
}
