import { AppLayout } from '@/components/layout/AppLayout';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Database, Upload, Plus, Search, FileText, FileSpreadsheet, Link2, FolderOpen } from 'lucide-react';

export default function KnowledgePage() {
  return (
    <AppLayout>
      <div className="space-y-6">
        <div className="flex items-center justify-between">
          <div>
            <h2 className="text-2xl font-bold tracking-tight">知识库</h2>
            <p className="text-muted-foreground">管理和检索专业知识文档</p>
          </div>
          <Button>
            <Plus className="mr-2 h-4 w-4" />
            添加文档
          </Button>
        </div>

        <div className="grid gap-4 md:grid-cols-3">
          <Card>
            <CardHeader className="flex flex-row items-center justify-between pb-2">
              <CardTitle className="text-sm font-medium">文档总数</CardTitle>
              <FileText className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">24</div>
              <p className="text-xs text-muted-foreground">+5 本月新增</p>
            </CardContent>
          </Card>
          <Card>
            <CardHeader className="flex flex-row items-center justify-between pb-2">
              <CardTitle className="text-sm font-medium">向量条目</CardTitle>
              <Database className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">1,234</div>
              <p className="text-xs text-muted-foreground">约 50 万字</p>
            </CardContent>
          </Card>
          <Card>
            <CardHeader className="flex flex-row items-center justify-between pb-2">
              <CardTitle className="text-sm font-medium">检索次数</CardTitle>
              <Search className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">456</div>
              <p className="text-xs text-muted-foreground">今日 23 次</p>
            </CardContent>
          </Card>
        </div>

        <Card>
          <CardHeader>
            <CardTitle>知识库文档</CardTitle>
            <CardDescription>上传和管理您的专业知识文档</CardDescription>
          </CardHeader>
          <CardContent>
            <div className="border-2 border-dashed rounded-lg p-8 text-center mb-6">
              <Upload className="h-8 w-8 mx-auto mb-2 text-muted-foreground" />
              <p className="text-sm text-muted-foreground mb-4">
                拖拽文档到这里，或点击上传
              </p>
              <div className="flex justify-center gap-2">
                <Button variant="secondary">
                  <FileText className="mr-2 h-4 w-4" />
                  上传文档
                </Button>
                <Button variant="secondary">
                  <Link2 className="mr-2 h-4 w-4" />
                  添加链接
                </Button>
              </div>
            </div>

            <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
              <Card className="cursor-pointer hover:bg-accent transition-colors">
                <CardHeader>
                  <div className="flex items-center gap-2">
                    <FileSpreadsheet className="h-5 w-5 text-primary" />
                    <CardTitle className="text-base">技术文档</CardTitle>
                  </div>
                </CardHeader>
                <CardContent>
                  <p className="text-sm text-muted-foreground mb-2">
                    包含技术栈说明、API文档等
                  </p>
                  <div className="flex justify-between text-xs text-muted-foreground">
                    <span>8 个文件</span>
                    <span>更新于 2 天前</span>
                  </div>
                </CardContent>
              </Card>

              <Card className="cursor-pointer hover:bg-accent transition-colors">
                <CardHeader>
                  <div className="flex items-center gap-2">
                    <FolderOpen className="h-5 w-5 text-primary" />
                    <CardTitle className="text-base">常见问题</CardTitle>
                  </div>
                </CardHeader>
                <CardContent>
                  <p className="text-sm text-muted-foreground mb-2">
                    用户常见问题解答整理
                  </p>
                  <div className="flex justify-between text-xs text-muted-foreground">
                    <span>15 个文件</span>
                    <span>更新于 1 周前</span>
                  </div>
                </CardContent>
              </Card>

              <Card className="cursor-pointer hover:bg-accent transition-colors">
                <CardHeader>
                  <div className="flex items-center gap-2">
                    <FileText className="h-5 w-5 text-primary" />
                    <CardTitle className="text-base">产品说明</CardTitle>
                  </div>
                </CardHeader>
                <CardContent>
                  <p className="text-sm text-muted-foreground mb-2">
                    产品功能介绍和使用指南
                  </p>
                  <div className="flex justify-between text-xs text-muted-foreground">
                    <span>12 个文件</span>
                    <span>更新于 3 天前</span>
                  </div>
                </CardContent>
              </Card>
            </div>
          </CardContent>
        </Card>
      </div>
    </AppLayout>
  );
}
