'use client';

import { useState, useEffect, useRef } from 'react';
import { AppLayout } from '@/components/layout/AppLayout';
import { Card, CardContent, CardDescription, CardFooter, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Textarea } from '@/components/ui/textarea';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { Dialog, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle, DialogTrigger } from '@/components/ui/dialog';
import { Database, Upload, Plus, Search, FileText, FileSpreadsheet, Link2, FolderOpen, Trash2, FileUp } from 'lucide-react';
import { api, KnowledgeDocument, KnowledgeStatsResponse } from '@/lib/api';

export function KnowledgeClient() {
  const [stats, setStats] = useState<KnowledgeStatsResponse | null>(null);
  const [documents, setDocuments] = useState<KnowledgeDocument[]>([]);
  const [loading, setLoading] = useState(true);
  const [selectedTab, setSelectedTab] = useState('all');
  const [searchQuery, setSearchQuery] = useState('');
  const [uploadDialogOpen, setUploadDialogOpen] = useState(false);
  const [uploadType, setUploadType] = useState<'file' | 'link' | 'text'>('file');
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [linkUrl, setLinkUrl] = useState('');
  const [linkTitle, setLinkTitle] = useState('');
  const [linkDescription, setLinkDescription] = useState('');
  const [textTitle, setTextTitle] = useState('');
  const [textContent, setTextContent] = useState('');
  const [textDescription, setTextDescription] = useState('');
  const [selectedCategory, setSelectedCategory] = useState('技术文档');
  
  const fileInputRef = useRef<HTMLInputElement>(null);

  const fetchStats = async () => {
    try {
      const data = await api.knowledge.getStats();
      setStats(data);
    } catch (error) {
      console.error('Failed to fetch knowledge stats:', error);
    }
  };

  const fetchDocuments = async () => {
    try {
      setLoading(true);
      const category = selectedTab === 'all' ? undefined : selectedTab;
      const data = await api.knowledge.getDocuments({
        category,
        search: searchQuery || undefined,
      });
      setDocuments(data.documents);
    } catch (error) {
      console.error('Failed to fetch knowledge documents:', error);
      setDocuments([]);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchStats();
    fetchDocuments();
  }, [selectedTab, searchQuery]);

  const handleFileSelect = (event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    if (file) {
      setSelectedFile(file);
    }
  };

  const handleUpload = async () => {
    try {
      if (uploadType === 'file' && selectedFile) {
        await api.knowledge.uploadDocument(selectedFile);
      } else if (uploadType === 'link' && linkUrl && linkTitle) {
        await api.knowledge.addLink(linkUrl, linkTitle, linkDescription, selectedCategory);
      } else if (uploadType === 'text' && textTitle && textContent) {
        await api.knowledge.addText(textTitle, textContent, textDescription, selectedCategory);
      }
      
      setUploadDialogOpen(false);
      resetForm();
      fetchStats();
      fetchDocuments();
    } catch (error) {
      console.error('Failed to upload:', error);
    }
  };

  const resetForm = () => {
    setSelectedFile(null);
    setLinkUrl('');
    setLinkTitle('');
    setLinkDescription('');
    setTextTitle('');
    setTextContent('');
    setTextDescription('');
    setSelectedCategory('技术文档');
  };

  const handleDelete = async (id: string) => {
    try {
      await api.knowledge.deleteDocument(id);
      fetchStats();
      fetchDocuments();
    } catch (error) {
      console.error('Failed to delete document:', error);
    }
  };

  const formatFileSize = (bytes: number): string => {
    if (bytes < 1024) return bytes + ' B';
    if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(2) + ' KB';
    return (bytes / 1024 / 1024).toFixed(2) + ' MB';
  };

  const getCategoryIcon = (category: string) => {
    switch (category) {
      case '技术文档':
        return <FileSpreadsheet className="h-5 w-5 text-primary" />;
      case '常见问题':
        return <FolderOpen className="h-5 w-5 text-primary" />;
      case '产品说明':
        return <FileText className="h-5 w-5 text-primary" />;
      default:
        return <FileText className="h-5 w-5 text-primary" />;
    }
  };

  return (
    <AppLayout>
      <div className="space-y-6">
        <div className="flex items-center justify-between">
          <div>
            <h2 className="text-2xl font-bold tracking-tight">知识库</h2>
            <p className="text-muted-foreground">管理和检索专业知识文档</p>
          </div>
          <Dialog open={uploadDialogOpen} onOpenChange={setUploadDialogOpen}>
            <DialogTrigger asChild>
              <Button>
                <Plus className="mr-2 h-4 w-4" />
                添加文档
              </Button>
            </DialogTrigger>
            <DialogContent className="sm:max-w-[500px]">
              <DialogHeader>
                <DialogTitle>添加到知识库</DialogTitle>
                <DialogDescription>
                  上传文档、添加链接或直接输入文本
                </DialogDescription>
              </DialogHeader>
              <Tabs value={uploadType} onValueChange={(v) => setUploadType(v as any)}>
                <TabsList className="grid w-full grid-cols-3">
                  <TabsTrigger value="file">上传文件</TabsTrigger>
                  <TabsTrigger value="link">添加链接</TabsTrigger>
                  <TabsTrigger value="text">输入文本</TabsTrigger>
                </TabsList>
                <TabsContent value="file" className="space-y-4 pt-4">
                  <input
                    type="file"
                    ref={fileInputRef}
                    onChange={handleFileSelect}
                    accept=".pdf,.txt,.md,.json,.csv,.docx"
                    className="hidden"
                  />
                  <div 
                    className="border-2 border-dashed rounded-lg p-8 text-center cursor-pointer hover:border-primary transition-colors"
                    onClick={() => fileInputRef.current?.click()}
                  >
                    {selectedFile ? (
                      <>
                        <FileUp className="h-8 w-8 mx-auto mb-2 text-primary" />
                        <p className="text-sm font-medium">{selectedFile.name}</p>
                        <p className="text-xs text-muted-foreground mt-1">
                          {(selectedFile.size / 1024).toFixed(2)} KB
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
                          拖拽文件到这里，或点击选择
                        </p>
                        <Button variant="secondary" className="mt-4">
                          选择文件
                        </Button>
                      </>
                    )}
                  </div>
                </TabsContent>
                <TabsContent value="link" className="space-y-4 pt-4">
                  <div className="space-y-2">
                    <Label htmlFor="linkUrl">链接地址</Label>
                    <Input 
                      id="linkUrl" 
                      placeholder="https://example.com" 
                      value={linkUrl}
                      onChange={(e) => setLinkUrl(e.target.value)}
                    />
                  </div>
                  <div className="space-y-2">
                    <Label htmlFor="linkTitle">标题</Label>
                    <Input 
                      id="linkTitle" 
                      placeholder="链接标题" 
                      value={linkTitle}
                      onChange={(e) => setLinkTitle(e.target.value)}
                    />
                  </div>
                  <div className="space-y-2">
                    <Label htmlFor="linkDescription">描述</Label>
                    <Textarea 
                      id="linkDescription" 
                      placeholder="简短描述..." 
                      value={linkDescription}
                      onChange={(e) => setLinkDescription(e.target.value)}
                    />
                  </div>
                </TabsContent>
                <TabsContent value="text" className="space-y-4 pt-4">
                  <div className="space-y-2">
                    <Label htmlFor="textTitle">标题</Label>
                    <Input 
                      id="textTitle" 
                      placeholder="文档标题" 
                      value={textTitle}
                      onChange={(e) => setTextTitle(e.target.value)}
                    />
                  </div>
                  <div className="space-y-2">
                    <Label htmlFor="textDescription">描述</Label>
                    <Input 
                      id="textDescription" 
                      placeholder="简短描述..." 
                      value={textDescription}
                      onChange={(e) => setTextDescription(e.target.value)}
                    />
                  </div>
                  <div className="space-y-2">
                    <Label htmlFor="textContent">内容</Label>
                    <Textarea 
                      id="textContent" 
                      placeholder="输入文档内容..." 
                      className="min-h-[200px]"
                      value={textContent}
                      onChange={(e) => setTextContent(e.target.value)}
                    />
                  </div>
                </TabsContent>
              </Tabs>
              <div className="space-y-2 pt-2">
                <Label htmlFor="category">分类</Label>
                <Select value={selectedCategory} onValueChange={setSelectedCategory}>
                  <SelectTrigger>
                    <SelectValue placeholder="选择分类" />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="技术文档">技术文档</SelectItem>
                    <SelectItem value="常见问题">常见问题</SelectItem>
                    <SelectItem value="产品说明">产品说明</SelectItem>
                  </SelectContent>
                </Select>
              </div>
              <DialogFooter>
                <Button variant="secondary" onClick={() => setUploadDialogOpen(false)}>
                  取消
                </Button>
                <Button onClick={handleUpload}>
                  添加
                </Button>
              </DialogFooter>
            </DialogContent>
          </Dialog>
        </div>

        <div className="grid gap-4 md:grid-cols-3">
          <Card>
            <CardHeader className="flex flex-row items-center justify-between pb-2">
              <CardTitle className="text-sm font-medium">文档总数</CardTitle>
              <FileText className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">{stats?.totalDocuments || 0}</div>
              <p className="text-xs text-muted-foreground">
                {stats?.categories?.reduce((sum, c) => sum + c.documentCount, 0) || 0} 个分类
              </p>
            </CardContent>
          </Card>
          <Card>
            <CardHeader className="flex flex-row items-center justify-between pb-2">
              <CardTitle className="text-sm font-medium">向量条目</CardTitle>
              <Database className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">{(stats?.totalVectors || 0).toLocaleString()}</div>
              <p className="text-xs text-muted-foreground">
                约 {Math.round((stats?.totalVectors || 0) * 0.5)} 万字
              </p>
            </CardContent>
          </Card>
          <Card>
            <CardHeader className="flex flex-row items-center justify-between pb-2">
              <CardTitle className="text-sm font-medium">检索次数</CardTitle>
              <Search className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">{(stats?.totalRetrievals || 0).toLocaleString()}</div>
              <p className="text-xs text-muted-foreground">
                今日 {stats?.todayRetrievals || 0} 次
              </p>
            </CardContent>
          </Card>
        </div>

        <Card>
          <CardHeader>
            <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
              <div>
                <CardTitle>知识库文档</CardTitle>
                <CardDescription>上传和管理您的专业知识文档</CardDescription>
              </div>
              <Input
                placeholder="搜索文档..."
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                className="max-w-xs"
                prefix={<Search className="h-4 w-4" />}
              />
            </div>
          </CardHeader>
          <CardContent className="space-y-4">
            <Tabs defaultValue="all" onValueChange={setSelectedTab}>
              <TabsList>
                <TabsTrigger value="all">全部</TabsTrigger>
                {stats?.categories?.map((cat) => (
                  <TabsTrigger key={cat.id} value={cat.name}>
                    {cat.name}
                  </TabsTrigger>
                ))}
              </TabsList>
              <TabsContent value={selectedTab} className="mt-4">
                {loading ? (
                  <div className="flex items-center justify-center py-8 text-muted-foreground">
                    加载中...
                  </div>
                ) : documents.length > 0 ? (
                  <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
                    {documents.map((doc) => (
                      <Card key={doc.id} className="cursor-pointer hover:bg-accent transition-colors">
                        <CardHeader>
                          <div className="flex items-start justify-between">
                            <div className="flex items-center gap-2">
                              {getCategoryIcon(doc.category)}
                              <CardTitle className="text-base">{doc.title}</CardTitle>
                            </div>
                            <Button 
                              variant="ghost" 
                              size="icon"
                              onClick={() => handleDelete(doc.id)}
                            >
                              <Trash2 className="h-4 w-4" />
                            </Button>
                          </div>
                        </CardHeader>
                        <CardContent>
                          <p className="text-sm text-muted-foreground mb-2">
                            {doc.description}
                          </p>
                          <div className="space-y-1">
                            <div className="flex justify-between text-xs text-muted-foreground">
                              <span>向量条目: {doc.vectorCount}</span>
                              <span>检索: {doc.retrievalCount}</span>
                            </div>
                            {doc.fileSize && (
                              <div className="text-xs text-muted-foreground">
                                大小: {doc.fileSize}
                              </div>
                            )}
                            <div className="text-xs text-muted-foreground">
                              更新于 {new Date(doc.updatedAt).toLocaleDateString('zh-CN')}
                            </div>
                          </div>
                        </CardContent>
                      </Card>
                    ))}
                  </div>
                ) : (
                  <div className="border-2 border-dashed rounded-lg p-8 text-center">
                    <Database className="h-8 w-8 mx-auto mb-2 text-muted-foreground" />
                    <p className="text-sm text-muted-foreground mb-4">
                      暂无文档，点击上方"添加文档"开始使用
                    </p>
                  </div>
                )}
              </TabsContent>
            </Tabs>
          </CardContent>
        </Card>
      </div>
    </AppLayout>
  );
}
