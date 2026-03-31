'use client';

import { useState } from 'react';
import { AppLayout } from '@/components/layout/AppLayout';
import { Card, CardContent, CardDescription, CardFooter, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { Switch } from '@/components/ui/switch';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { Progress } from '@/components/ui/progress';
import { BrainCircuit, Plus, Upload, Play, Pause, Trash2, Settings, Database, Zap, RefreshCw, AlertCircle } from 'lucide-react';
import { Dialog, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle, DialogTrigger } from '@/components/ui/dialog';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Textarea } from '@/components/ui/textarea';
import { Skeleton } from '@/components/ui/skeleton';
import { useLoras } from '@/hooks/useLoras';

const styleMap: Record<string, string> = {
  'casual': '闲聊',
  'professional': '专业',
  'technical': '技术',
  'friendly': '友好',
  'minamo': '水菜萌',
};

export default function LoraPage() {
  const [activeTab, setActiveTab] = useState('all');
  const [isTraining, setIsTraining] = useState(false);
  const [trainingProgress, setTrainingProgress] = useState(0);
  const { loras, loading, error, refetch, toggleLoraStatus } = useLoras();

  // 过滤LoRA模型
  const filteredLoras = loras.filter(lora => {
    if (activeTab === 'all') return true;
    if (activeTab === 'active') return lora.status === 'active';
    if (activeTab === 'inactive') return lora.status === 'inactive';
    return true;
  });

  const startTraining = () => {
    setIsTraining(true);
    setTrainingProgress(0);
    const interval = setInterval(() => {
      setTrainingProgress(prev => {
        if (prev >= 100) {
          clearInterval(interval);
          setIsTraining(false);
          return 100;
        }
        return prev + Math.random() * 5;
      });
    }, 500);
  };

  const handleToggleStatus = async (id: string) => {
    try {
      await toggleLoraStatus(id);
    } catch (err) {
      console.error('Failed to toggle lora status:', err);
    }
  };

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
            <h2 className="text-2xl font-bold tracking-tight">LoRA 管理</h2>
            <p className="text-muted-foreground">管理和训练个性化回复风格模型</p>
          </div>
          <div className="flex gap-2">
            <Button variant="ghost" size="icon" onClick={refetch} disabled={loading}>
              <RefreshCw className={`h-4 w-4 ${loading ? 'animate-spin' : ''}`} />
            </Button>
            <Dialog>
              <DialogTrigger asChild>
                <Button>
                  <Plus className="mr-2 h-4 w-4" />
                  新建 LoRA
                </Button>
              </DialogTrigger>
              <DialogContent className="sm:max-w-[500px]">
                <DialogHeader>
                  <DialogTitle>训练新 LoRA 模型</DialogTitle>
                  <DialogDescription>
                    上传您的聊天记录来训练个性化的回复风格
                  </DialogDescription>
                </DialogHeader>
                <div className="space-y-4 py-4">
                  <div className="space-y-2">
                    <Label htmlFor="name">模型名称</Label>
                    <Input id="name" placeholder="例如：工作模式" />
                  </div>
                  <div className="space-y-2">
                    <Label htmlFor="description">描述</Label>
                    <Textarea id="description" placeholder="描述这个风格的特点..." />
                  </div>
                  <div className="space-y-2">
                    <Label>训练数据</Label>
                    <div className="border-2 border-dashed rounded-lg p-8 text-center">
                      <Upload className="h-8 w-8 mx-auto mb-2 text-muted-foreground" />
                      <p className="text-sm text-muted-foreground">
                        拖拽聊天记录文件到这里，或点击上传
                      </p>
                      <Button variant="secondary" className="mt-4">
                        选择文件
                      </Button>
                    </div>
                  </div>
                  <div className="space-y-2">
                    <Label htmlFor="steps">训练步数</Label>
                    <Input id="steps" type="number" placeholder="5000" />
                  </div>
                </div>
                <DialogFooter>
                  <Button variant="secondary">取消</Button>
                  <Button onClick={startTraining}>开始训练</Button>
                </DialogFooter>
              </DialogContent>
            </Dialog>
          </div>
        </div>

        {isTraining && (
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <Zap className="h-5 w-5 animate-pulse text-primary" />
                正在训练中...
              </CardTitle>
              <CardDescription>请勿关闭此页面，训练完成后会自动保存</CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              <Progress value={trainingProgress} className="h-2" />
              <div className="flex justify-between text-sm text-muted-foreground">
                <span>进度: {Math.round(trainingProgress)}%</span>
                <span>预计剩余时间: {Math.round((100 - trainingProgress) / 2)}s</span>
              </div>
            </CardContent>
          </Card>
        )}

        <Tabs defaultValue="all" value={activeTab} onValueChange={setActiveTab}>
          <TabsList>
            <TabsTrigger value="all">全部</TabsTrigger>
            <TabsTrigger value="active">已启用</TabsTrigger>
            <TabsTrigger value="inactive">已停用</TabsTrigger>
          </TabsList>
          <TabsContent value="all" className="mt-4">
            {loading ? (
              <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
                {[1, 2, 3].map((i) => (
                  <Card key={i}>
                    <CardHeader>
                      <Skeleton className="h-6 w-3/4" />
                      <Skeleton className="h-4 w-full mt-2" />
                    </CardHeader>
                    <CardContent className="space-y-4">
                      <Skeleton className="h-4 w-full" />
                      <Skeleton className="h-4 w-full" />
                      <Skeleton className="h-2 w-full" />
                      <Skeleton className="h-4 w-full" />
                    </CardContent>
                    <CardFooter className="border-t pt-4">
                      <Skeleton className="h-8 w-full" />
                    </CardFooter>
                  </Card>
                ))}
              </div>
            ) : (
              <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
                {filteredLoras.length === 0 ? (
                  <div className="col-span-full text-center py-12">
                    <p className="text-muted-foreground">暂无 LoRA 模型</p>
                  </div>
                ) : (
                  filteredLoras.map((lora) => (
                    <Card key={lora.id} className={lora.status === 'active' ? 'border-primary' : ''}>
                      <CardHeader>
                        <div className="flex items-start justify-between">
                          <div>
                            <CardTitle className="flex items-center gap-2">
                              {lora.name}
                              {lora.status === 'active' && (
                                <Badge variant="default">当前使用</Badge>
                              )}
                            </CardTitle>
                            <CardDescription>{lora.description}</CardDescription>
                          </div>
                          <BrainCircuit className="h-5 w-5 text-muted-foreground" />
                        </div>
                      </CardHeader>
                      <CardContent className="space-y-4">
                        <div className="flex items-center justify-between text-sm">
                          <span className="text-muted-foreground">风格类型</span>
                          <Badge variant="secondary">
                            {styleMap[lora.style] || lora.style}
                          </Badge>
                        </div>
                        <div className="flex items-center justify-between text-sm">
                          <span className="text-muted-foreground">模型大小</span>
                          <span>{lora.size}</span>
                        </div>
                        <div className="space-y-2">
                          <div className="flex justify-between text-sm">
                            <span className="text-muted-foreground">训练进度</span>
                            <span>{lora.trainedSteps}/{lora.totalSteps}</span>
                          </div>
                          <Progress 
                            value={(lora.trainedSteps / lora.totalSteps) * 100} 
                            className="h-2" 
                          />
                        </div>
                        <div className="flex items-center justify-between text-sm">
                          <span className="text-muted-foreground">创建时间</span>
                          <span>{lora.createdAt}</span>
                        </div>
                      </CardContent>
                      <CardFooter className="border-t pt-4">
                        <div className="flex w-full items-center justify-between">
                          <div className="flex items-center gap-2">
                            <Switch
                              checked={lora.status === 'active'}
                              onCheckedChange={() => handleToggleStatus(lora.id)}
                            />
                            <span className="text-sm">
                              {lora.status === 'active' ? '已启用' : '已停用'}
                            </span>
                          </div>
                          <div className="flex gap-2">
                            <Button variant="ghost" size="icon">
                              <Settings className="h-4 w-4" />
                            </Button>
                            <Button variant="ghost" size="icon">
                              <Trash2 className="h-4 w-4" />
                            </Button>
                          </div>
                        </div>
                      </CardFooter>
                    </Card>
                  ))
                )}
              </div>
            )}
          </TabsContent>
        </Tabs>

        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <Database className="h-5 w-5" />
              训练数据集
            </CardTitle>
            <CardDescription>管理用于训练 LoRA 模型的聊天记录数据</CardDescription>
          </CardHeader>
          <CardContent>
            <div className="border-2 border-dashed rounded-lg p-8 text-center">
              <Database className="h-8 w-8 mx-auto mb-2 text-muted-foreground" />
              <p className="text-sm text-muted-foreground mb-4">
                暂无训练数据集，上传您的聊天记录开始训练
              </p>
              <Button>
                <Upload className="mr-2 h-4 w-4" />
                上传聊天记录
              </Button>
            </div>
          </CardContent>
        </Card>
      </div>
    </AppLayout>
  );
}
