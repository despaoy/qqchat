# QQ智能助手 - 项目文档

## 项目概述

基于本地大语言模型的QQ智能助手管理平台，提供个性化回复风格定制、历史记录管理和系统监控功能。

### 核心功能
- **消息监听与响应**：自动响应QQ群聊和私聊中的@消息
- **本地智能回复**：集成本地大语言模型生成个性化回复
- **LoRA风格微调**：支持训练和切换多种回复风格
- **历史记录管理**：完整的对话历史查询和统计功能
- **系统监控**：实时监控服务运行状态和资源使用

## 技术栈

- **Framework**: Next.js 16 (App Router)
- **Core**: React 19
- **Language**: TypeScript 5
- **UI 组件**: shadcn/ui (基于 Radix UI)
- **Styling**: Tailwind CSS 4
- **图表**: Recharts
- **主题**: next-themes

## 目录结构

```
├── public/                      # 静态资源
├── scripts/                     # 构建与启动脚本
├── src/
│   ├── app/                     # 页面路由与布局
│   │   ├── page.tsx            # 仪表盘首页
│   │   ├── layout.tsx          # 根布局
│   │   ├── history/            # 历史记录页面
│   │   ├── lora/               # LoRA管理页面
│   │   ├── monitor/            # 系统监控页面
│   │   ├── knowledge/          # 知识库页面
│   │   └── settings/           # 设置页面
│   ├── components/
│   │   ├── layout/             # 布局组件
│   │   │   ├── Sidebar.tsx    # 侧边栏导航
│   │   │   └── AppLayout.tsx  # 应用主布局
│   │   ├── dashboard/          # 仪表盘组件
│   │   │   ├── StatCard.tsx   # 统计卡片
│   │   │   ├── RecentActivity.tsx  # 最近活动
│   │   │   └── ActivityChart.tsx   # 活动图表
│   │   ├── ui/                 # Shadcn UI 组件库
│   │   └── ThemeToggle.tsx     # 主题切换组件
│   ├── hooks/                  # 自定义 Hooks
│   └── lib/                    # 工具库
└── ...
```

## 核心页面说明

### 1. 仪表盘 (/)
- 展示关键运行指标：今日回复数、平均响应时间、活跃会话、模型负载
- 活动趋势图表：展示消息和回复的时间分布
- 模型状态卡片：显示当前使用的模型和LoRA配置
- 最近活动列表：展示最新的对话记录
- 快捷操作：提供常用功能的快速访问

### 2. 历史记录 (/history)
- 多条件筛选：支持按会话类型、LoRA风格、关键词搜索
- 对话记录表格：展示完整的对话历史
- 数据导出功能：支持导出历史记录数据
- 详细信息查看：可查看单条对话的完整内容

### 3. LoRA管理 (/lora)
- LoRA模型列表：展示所有已训练的风格模型
- 模型状态切换：启用/停用不同的LoRA风格
- 新建LoRA训练：支持上传聊天记录训练新风格
- 训练进度监控：实时显示训练进度和状态
- 训练数据管理：管理用于训练的聊天记录数据集

### 4. 系统监控 (/monitor)
- 资源使用监控：CPU、GPU、内存、磁盘使用率
- 服务状态：显示各服务模块的运行状态
- 网络状态：WebSocket连接、延迟、API成功率等
- 实时指标：动态更新的系统运行数据

### 5. 知识库 (/knowledge)
- 文档管理：上传和管理专业知识文档
- 检索统计：显示知识库使用情况
- 分类管理：按类别组织知识文档
- 多种格式支持：支持文本、PDF、链接等

### 6. 设置 (/settings)
- 通用设置：系统名称、语言、时区等
- 机器人配置：自动回复、延迟时间等
- 模型参数：温度、生成长度、上下文窗口等
- 通知配置：错误告警、统计报告等
- 安全设置：敏感词过滤、内容审核等

## 开发规范

### 代码风格
- 使用TypeScript确保类型安全
- 遵循React Hooks最佳实践
- 客户端组件使用'use client'指令
- 使用shadcn/ui组件保持UI一致性

### 主题和样式
- 使用CSS变量定义主题颜色
- 支持明暗主题切换
- 响应式设计支持多端访问
- 遵循tech-purple配色方案

### 包管理
**仅允许使用 pnpm** 作为包管理器：
```bash
pnpm add <package>          # 安装依赖
pnpm add -D <package>       # 安装开发依赖
pnpm install                 # 安装所有依赖
```

## 快速开始

### 开发环境
```bash
pnpm install
pnpm dev
```

### 生产构建
```bash
pnpm build
pnpm start
```

## 关键文件位置

| 功能 | 文件路径 |
|------|---------|
| 主布局 | `src/app/layout.tsx` |
| 侧边栏 | `src/components/layout/Sidebar.tsx` |
| 仪表盘 | `src/app/page.tsx` |
| 全局样式 | `src/app/globals.css` |
| 主题配置 | `src/app/globals.css` (CSS变量) |

## 注意事项

- 所有页面都使用`AppLayout`组件包裹以保持一致布局
- 客户端交互需要添加'use client'指令
- 使用CSS主题变量而非硬编码颜色
- 遵循shadcn/ui组件使用规范
- 保持响应式设计，适配不同屏幕尺寸
