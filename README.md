# 🤖 QQ智能助手 - Windows 版本

这是一个基于 Next.js 16 + shadcn/ui 的QQ智能助手管理平台，支持自动响应、LoRA微调、历史记录管理等功能。

**本项目专为 Windows 环境优化！**

---

## 🚀 快速开始

### 📋 文档导航

| 文档 | 说明 |
|------|------|
| [WINDOWS_SETUP_GUIDE.md](WINDOWS_SETUP_GUIDE.md) | ✨ Windows 完整配置指南 |

---

## 🎯 最简单的启动方式

### 方式1：双击运行（推荐）

直接双击 `start-easy.bat` 文件即可！

### 方式2：命令提示符 (CMD)

```cmd
start-easy.bat
```

### 方式3：PowerShell（推荐）

```powershell
.\start-easy.ps1
```

### 方式4：手动启动

```cmd
# 安装依赖
pnpm install

# 启动前端
pnpm dev
```

启动后，在浏览器中打开：**http://localhost:5000**

---

## 📦 前置要求

### 必需软件

1. **Node.js** (18.x 或更高版本)
   - 下载地址：https://nodejs.org/
   - 选择 LTS 版本下载安装

2. **pnpm** (包管理器)
   - 安装 Node.js 后，在命令提示符执行：
   ```cmd
   npm install -g pnpm
   ```

### 可选软件（后端需要）

1. **Python** (3.10 或更高版本)
   - 下载地址：https://www.python.org/downloads/
   - **重要**：安装时勾选 "Add Python to PATH"

---

## 🔧 启动后端（Python）

### 方式1：自动设置（推荐）

```cmd
# 双击运行或在命令提示符执行
setup-local-backend.bat
```

### 方式2：PowerShell

```powershell
.\setup-local-backend.ps1
```

### 方式3：手动设置

```cmd
# 进入后端目录
cd backend

# 创建虚拟环境
python -m venv venv

# 激活虚拟环境
venv\Scripts\activate

# 安装依赖
pip install -r requirements.txt

# 启动后端
python main.py
```

后端API文档：**http://localhost:8080/docs**

---

## 📂 项目结构

```
projects/
├── src/                      # 源代码目录
│   ├── app/                  # Next.js App Router
│   │   ├── page.tsx          # 首页
│   │   ├── layout.tsx        # 布局
│   │   └── ...              # 其他页面
│   ├── components/           # React 组件
│   │   ├── ui/              # shadcn/ui 组件
│   │   └── ...
│   └── ...
├── backend/                  # 后端（Python）
│   ├── main.py              # 主程序
│   ├── requirements.txt     # Python 依赖
│   └── ...
├── scripts/                  # 脚本目录
│   ├── dev.bat              # 开发启动（CMD）
│   ├── dev.ps1              # 开发启动（PowerShell）
│   ├── build.bat            # 构建（CMD）
│   ├── build.ps1            # 构建（PowerShell）
│   └── start.bat            # 生产启动（CMD）
├── public/                   # 静态资源
├── start-easy.bat           # 快速启动（CMD）⭐
├── start-easy.ps1           # 快速启动（PowerShell）⭐
├── setup-local-backend.bat  # 后端设置（CMD）⭐
├── setup-local-backend.ps1  # 后端设置（PowerShell）⭐
├── WINDOWS_SETUP_GUIDE.md  # Windows 完整指南
└── README.md                # 本文件
```

---

## 🎮 开发说明

### 热更新

开发模式下，修改代码后会自动刷新浏览器，无需手动重启！

### 可用脚本

| 脚本 | 说明 |
|------|------|
| `pnpm dev` | 启动开发服务器 |
| `pnpm build` | 构建生产版本 |
| `pnpm start` | 启动生产服务器 |

---

## 📚 更多帮助

详细的配置说明和故障排除，请查看：

**[WINDOWS_SETUP_GUIDE.md](WINDOWS_SETUP_GUIDE.md)**

---

## ❓ 常见问题

### 问：可以不使用Docker连接QQ吗？

**可以！** 本项目完全不需要Docker，所有组件都在本地运行：
- ✅ 前端 - Next.js (Windows 本地)
- ✅ 后端 - Python FastAPI (Windows 本地)
- ✅ NapCat - QQ协议客户端 (Windows 本地)

### 问：如何连接真实的QQ号？

详见 [WINDOWS_SETUP_GUIDE.md](WINDOWS_SETUP_GUIDE.md) 中的 NapCat 配置部分。

### 问：遇到执行策略限制（PowerShell）？

以管理员身份打开 PowerShell，执行：

```powershell
Set-ExecutionPolicy RemoteSigned -Scope CurrentUser
```

---

## 🎉 开始使用

现在，**双击 `start-easy.bat`** 开始您的QQ智能助手之旅吧！

有任何问题，随时查看 [WINDOWS_SETUP_GUIDE.md](WINDOWS_SETUP_GUIDE.md)！
