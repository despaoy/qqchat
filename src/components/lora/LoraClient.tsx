'use client';

import { useState, useEffect, useRef } from 'react';
import { AppLayout } from '@/components/layout/AppLayout';
import { Card, CardContent, CardDescription, CardFooter, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { Switch } from '@/components/ui/switch';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { Progress } from '@/components/ui/progress';
import { BrainCircuit, Plus, Upload, Play, Pause, Trash2, Settings, Database, Zap, FileText } from 'lucide-react';
import { Dialog, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle, DialogTrigger } from '@/components/ui/dialog';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Textarea } from '@/components/ui/textarea';
import { api, LoraModel } from '@/lib/api';
import { mockLoras } from '@/lib/mockData';

export function LoraClient() {
  const [loras, setLoras] = useState<LoraModel[]>([]);
  const [isTraining, setIsTraining] = useState(false);
  const [trainingProgress, setTrainingProgress] = useState(0);
  const [loading, setLoading] = useState(true);
  const [selectedTab, setSelectedTab] = useState('all');
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [datasets, setDatasets] = useState<{ id: string; name: string; size: string; uploadedAt: string }[]>([]);
  const [settingsDialogOpen, setSettingsDialogOpen] = useState(false);
  const [deleteConfirmOpen, setDeleteConfirmOpen] = useState(false);
  const [selectedLora, setSelectedLora] = useState<LoraModel | null>(null);
  const [editName, setEditName] = useState('');
  const [editDescription, setEditDescription] = useState('');
  
  const fileInputRef = useRef<HTMLInputElement>(null);
  const datasetFileInputRef = useRef<HTMLInputElement>(null);

  const fetchLoras = async () => {
    try {
      setLoading(true);
      const status = selectedTab === 'all' ? undefined : selectedTab;
      const data = await api.loras.get(status);
      setLoras(data.loras);
    } catch (error) {
      console.error('Failed to fetch loras from API, using mock data:', error);
      setLoras(mockLoras as unknown as LoraModel[]);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchLoras();
  }, [selectedTab]);

  const toggleLoraStatus = async (id: string, currentStatus: 'active' | 'inactive') => {
    try {
      const newStatus = currentStatus === 'active' ? 'inactive' : 'active';
      await api.loras.updateStatus(id, newStatus);
      fetchLoras();
    } catch (error) {
      console.error('Failed to update lora status:', error);
    }
  };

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

  const handleFileSelect = (event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    if (file) {
      setSelectedFile(file);
    }
  };

  const handleDatasetFileSelect = (event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    if (file) {
      const newDataset = {
        id: Date.now().toString(),
        name: file.name,
        size: (file.size / 1024 / 1024).toFixed(2) + ' MB',
        uploadedAt: new Date().toLocaleString('zh-CN'),
      };
      setDatasets(prev => [...prev, newDataset]);
    }
  };

  const formatFileSize = (bytes: number): string => {
    if (bytes < 1024) return bytes + ' B';
    if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(2) + ' KB';
    return (bytes / 1024 / 1024).toFixed(2) + ' MB';
  };

  const handleOpenSettings = (lora: LoraModel) => {
    setSelectedLora(lora);
    setEditName(lora.name);
    setEditDescription(lora.description);
    setSettingsDialogOpen(true);
  };

  const handleSaveSettings = () => {
    if (selectedLora) {
      alert('LoRA设置已更新（演示功能）');
      setSettingsDialogOpen(false);
    }
  };

  const handleOpenDeleteConfirm = (lora: LoraModel) => {
    setSelectedLora(lora);
    setDeleteConfirmOpen(true);
  };

  const handleDeleteLora = () => {
    if (selectedLora) {
      alert(`LoRA模型 "${selectedLora.name}" 已删除（演示功能）`);
      setDeleteConfirmOpen(false);
      fetchLoras();
    }
  };

  return (
    <AppLayout>
      <div className="space-y-6">
        <div className="flex items-center justify-between">
          <div>
            <h2 className="text-2xl font-bold tracking-tight">LoRA 管理</h2>
            <p className="text-muted-foreground">管理和训练个性化回复风格模型</p>
          </div>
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
                  <input
                    type="file"
                    ref={fileInputRef}
                    onChange={handleFileSelect}
                    accept=".json,.txt,.csv"
                    className="hidden"
                  />
                  <div 
                    className="border-2 border-dashed rounded-lg p-8 text-center cursor-pointer hover:border-primary transition-colors"
                    onClick={() => fileInputRef.current?.click()}
                  >
                    {selectedFile ? (
                      <>
                        <FileText className="h-8 w-8 mx-auto mb-2 text-primary" />
                        <p className="text-sm font-medium">{selectedFile.name}</p>
                        <p className="text-xs text-muted-foreground mt-1">
                          {formatFileSize(selectedFile.size)}
                        </p>
                        <Button 
                          variant="secondary" 
                          size="sm" 
                          className="mt-3"
                          onClick={(e) => {
                            e.stopPropagation();
                            setSelectedFile(null);
                          }}
                        >
                          更换文件
                        </Button>
                      </>
                    ) : (
                      <>
                        <Upload className="h-8 w-8 mx-auto mb-2 text-muted-foreground" />
                        <p className="text-sm text-muted-foreground">
                          拖拽聊天记录文件到这里，或点击上传
                        </p>
                        <Button variant="secondary" className="mt-4">
                          选择文件
                        </Button>
                      </>
                    )}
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

        <Tabs defaultValue="all" onValueChange={setSelectedTab}>
          <TabsList>
            <TabsTrigger value="all">全部</TabsTrigger>
            <TabsTrigger value="active">已启用</TabsTrigger>
            <TabsTrigger value="inactive">已停用</TabsTrigger>
          </TabsList>
          <TabsContent value={selectedTab} className="mt-4">
            {loading ? (
              <div className="flex items-center justify-center py-8 text-muted-foreground">
                加载中...
              </div>
            ) : (
              <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
                {loras.map((lora) => (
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
                          {lora.style === 'casual' && '闲聊'}
                          {lora.style === 'professional' && '专业'}
                          {lora.style === 'technical' && '技术'}
                          {lora.style === 'friendly' && '友好'}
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
                        <Progress value={(lora.trainedSteps / lora.totalSteps) * 100} className="h-2" />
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
                            onCheckedChange={() => toggleLoraStatus(lora.id, lora.status)}
                          />
                          <span className="text-sm">
                            {lora.status === 'active' ? '已启用' : '已停用'}
                          </span>
                        </div>
                        <div className="flex gap-2">
                          <Button variant="ghost" size="icon" onClick={() => handleOpenSettings(lora)}>
                            <Settings className="h-4 w-4" />
                          </Button>
                          <Button variant="ghost" size="icon" onClick={() => handleOpenDeleteConfirm(lora)}>
                            <Trash2 className="h-4 w-4" />
                          </Button>
                        </div>
                      </div>
                    </CardFooter>
                  </Card>
                ))}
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
            <input
              type="file"
              ref={datasetFileInputRef}
              onChange={handleDatasetFileSelect}
              accept=".json,.txt,.csv"
              multiple
              className="hidden"
            />
            {datasets.length > 0 ? (
              <div className="space-y-3">
                {datasets.map((dataset) => (
                  <div key={dataset.id} className="flex items-center justify-between p-3 border rounded-lg">
                    <div className="flex items-center gap-3">
                      <FileText className="h-5 w-5 text-muted-foreground" />
                      <div>
                        <p className="font-medium text-sm">{dataset.name}</p>
                        <p className="text-xs text-muted-foreground">{dataset.size} · {dataset.uploadedAt}</p>
                      </div>
                    </div>
                    <Button 
                      variant="ghost" 
                      size="icon"
                      onClick={() => setDatasets(prev => prev.filter(d => d.id !== dataset.id))}
                    >
                      <Trash2 className="h-4 w-4" />
                    </Button>
                  </div>
                ))}
                <Button 
                  variant="secondary" 
                  className="w-full mt-2"
                  onClick={() => datasetFileInputRef.current?.click()}
                >
                  <Upload className="mr-2 h-4 w-4" />
                  添加更多文件
                </Button>
              </div>
            ) : (
              <div 
                className="border-2 border-dashed rounded-lg p-8 text-center cursor-pointer hover:border-primary transition-colors"
                onClick={() => datasetFileInputRef.current?.click()}
              >
                <Database className="h-8 w-8 mx-auto mb-2 text-muted-foreground" />
                <p className="text-sm text-muted-foreground mb-4">
                  暂无训练数据集，上传您的聊天记录开始训练
                </p>
                <Button>
                  <Upload className="mr-2 h-4 w-4" />
                  上传聊天记录
                </Button>
              </div>
            )}
          </CardContent>
        </Card>

        <Dialog open={settingsDialogOpen} onOpenChange={setSettingsDialogOpen}>
          <DialogContent className="sm:max-w-[450px]">
            <DialogHeader>
              <DialogTitle>LoRA 设置</DialogTitle>
              <DialogDescription>
                {selectedLora?.name && `编辑 "${selectedLora.name}" 的设置`}
              </DialogDescription>
            </DialogHeader>
            {selectedLora && (
              <div className="space-y-4">
                <div className="space-y-2">
                  <Label htmlFor="editName">模型名称</Label>
                  <Input 
                    id="editName" 
                    value={editName}
                    onChange={(e) => setEditName(e.target.value)}
                  />
                </div>
                <div className="space-y-2">
                  <Label htmlFor="editDescription">描述</Label>
                  <Textarea 
                    id="editDescription" 
                    value={editDescription}
                    onChange={(e) => setEditDescription(e.target.value)}
                  />
                </div>
                <div className="space-y-2">
                  <Label>风格类型</Label>
                  <div className="text-sm text-muted-foreground">{selectedLora.style}</div>
                </div>
                <div className="space-y-2">
                  <Label>模型大小</Label>
                  <div className="text-sm text-muted-foreground">{selectedLora.size}</div>
                </div>
                <div className="space-y-2">
                  <Label>训练进度</Label>
                  <Progress value={(selectedLora.trainedSteps / selectedLora.totalSteps) * 100} className="h-2" />
                  <div className="text-xs text-muted-foreground">
                    {selectedLora.trainedSteps}/{selectedLora.totalSteps} 步
                  </div>
                </div>
              </div>
            )}
            <DialogFooter>
              <Button variant="secondary" onClick={() => setSettingsDialogOpen(false)}>
                取消
              </Button>
              <Button onClick={handleSaveSettings}>
                保存
              </Button>
            </DialogFooter>
          </DialogContent>
        </Dialog>

        <Dialog open={deleteConfirmOpen} onOpenChange={setDeleteConfirmOpen}>
          <DialogContent className="sm:max-w-[400px]">
            <DialogHeader>
              <DialogTitle>确认删除</DialogTitle>
              <DialogDescription>
                {selectedLora && `确定要删除 LoRA 模型 "${selectedLora.name}" 吗？此操作不可恢复。`}
              </DialogDescription>
            </DialogHeader>
            <DialogFooter>
              <Button variant="secondary" onClick={() => setDeleteConfirmOpen(false)}>
                取消
              </Button>
              <Button variant="destructive" onClick={handleDeleteLora}>
                <Trash2 className="mr-2 h-4 w-4" />
                删除
              </Button>
            </DialogFooter>
          </DialogContent>
        </Dialog>
      </div>
    </AppLayout>
  );
}
