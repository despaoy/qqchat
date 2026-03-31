# QQ智能助手 - 项目开发规范

## 项目概览

基于Next.js 16的QQ智能助手管理平台，提供仪表盘、历史记录、LoRA管理、系统监控等功能。已适配为纯Windows版本，前端连接真实后端API。

## 技术栈

- **框架**: Next.js 16 (App Router)
- **核心**: React 19
- **语言**: TypeScript 5
- **UI组件**: shadcn/ui + Tailwind CSS 4
- **包管理**: pnpm
- **后端**: Python FastAPI (端口8080)
- **主题**: tech-purple

## 目录结构

```
.
├── src/
│   ├── app/                    # Next.js App Router页面
│   │   ├── api/               # API路由
│   │   │   ├── loras/         # LoRA模型API
│   │   │   ├── messages/      # 消息记录API
│   │   │   └── stats/         # 统计数据API
│   │   ├── history/           # 历史记录页面
│   │   ├── knowledge/         # 知识库页面
│   │   ├── lora/              # LoRA管理页面
│   │   ├── monitor/           # 系统监控页面
│   │   ├── settings/          # 设置页面
│   │   ├── DashboardClient.tsx # 仪表盘客户端组件
│   │   ├── globals.css        # 全局样式
│   │   ├── layout.tsx         # 根布局
│   │   └── page.tsx           # 首页(仪表盘)
│   ├── components/             # React组件
│   │   ├── dashboard/         # 仪表盘组件
│   │   ├── layout/            # 布局组件
│   │   └── ui/                # shadcn/ui组件
│   ├── hooks/                 # 自定义Hooks
│   │   ├── useLoras.ts        # LoRA管理Hook
│   │   ├── useMessages.ts     # 消息记录Hook
│   │   └── useStats.ts        # 统计数据Hook
│   └── lib/                   # 工具库
│       ├── api.ts             # API客户端
│       ├── mockData.ts        # 模拟数据
│       └── utils.ts           # 工具函数
├── backend/                   # 后端服务
│   ├── main.py               # FastAPI主文件
│   ├── init.sql              # 数据库初始化
│   └── requirements.txt      # Python依赖
├── scripts/                   # Windows脚本
│   ├── build.bat/.ps1
│   ├── dev.bat/.ps1
│   └── start.bat/.ps1
└── public/                    # 静态资源
```

## 核心文件说明

### API客户端 (src/lib/api.ts)

统一管理后端API调用，连接到 `http://localhost:8080`

**主要接口**:
- `getStats()` - 获取统计数据
- `getMessages(limit, offset)` - 获取消息记录
- `getLoras()` - 获取LoRA模型列表
- `toggleLoraStatus(id)` - 切换LoRA状态

### 自定义Hooks

**src/hooks/useStats.ts** - 统计数据Hook
- 自动刷新（每30秒）
- 加载状态和错误处理

**src/hooks/useMessages.ts** - 消息记录Hook
- 支持分页
- 加载状态和错误处理

**src/hooks/useLoras.ts** - LoRA管理Hook
- 支持状态切换
- 加载状态和错误处理

### 页面组件

**src/app/page.tsx** - 仪表盘（服务器组件）
- 定义metadata
- 渲染DashboardClient

**src/app/DashboardClient.tsx** - 仪表盘客户端组件
- 使用useStats Hook
- 展示统计卡片和图表

## 开发规范

### Next.js 16 App Router规范

1. **服务器组件 vs 客户端组件**
   - 页面默认是服务器组件
   - 需要使用React Hooks的组件必须标记 `'use client'`
   - metadata只能在服务器组件中导出

2. **文件命名**
   - 页面文件: `page.tsx`
   - 布局文件: `layout.tsx`
   - API路由: `route.ts`
   - 客户端组件: 使用清晰的名称，如 `DashboardClient.tsx`

### TypeScript规范

- 严格模式启用
- 禁止使用 `any` 类型
- 使用接口定义API响应类型
- 组件Props使用TypeScript类型定义

### 样式规范

- 使用Tailwind CSS 4
- 使用shadcn/ui组件库
- 遵循tech-purple主题配色
- 使用语义化的CSS变量（`bg-background`, `text-primary`等）

### 组件规范

- 优先使用shadcn/ui组件
- 自定义组件放在 `src/components/` 目录
- 组件文件使用PascalCase命名
- 组件应该有明确的单一职责

## 构建和运行

### 开发环境

```bash
# 安装依赖
pnpm install

# 启动开发服务器（端口5000）
pnpm dev
# 或使用Windows脚本
scripts/dev.bat
```

### 生产环境

```bash
# 构建
pnpm build
# 或使用Windows脚本
scripts/build.bat

# 启动生产服务器
pnpm start
# 或使用Windows脚本
scripts/start.bat
```

### 类型检查

```bash
npx tsc --noEmit
```

## 后端API

后端运行在 `http://localhost:8080`

**主要端点**:
- `GET /health` - 健康检查
- `GET /api/stats` - 获取统计数据
- `GET /api/messages` - 获取消息记录
- `GET /api/loras` - 获取LoRA模型列表
- `POST /api/loras/{id}/toggle` - 切换LoRA状态

## 常见问题

### TypeScript类型错误

确保所有依赖已正确安装：
```bash
pnpm install
```

### 客户端组件中的metadata错误

metadata只能在服务器组件中导出。如果需要在客户端组件所在的页面定义metadata，将页面拆分为：
1. 服务器组件（定义metadata和布局）
2. 客户端组件（处理交互逻辑）

### API连接失败

确保后端服务正在运行在 `http://localhost:8080`

## 测试说明

- 类型检查: `npx tsc --noEmit`
- 手动测试: 访问 `http://localhost:5000`
- API测试: 使用curl或Postman测试后端端点

## 安全注意事项

- 不要在前端代码中暴露敏感信息
- API密钥等敏感信息使用环境变量
- 前端通过环境变量 `NEXT_PUBLIC_API_URL` 配置后端地址
