# 🪟 Windows 运行指南

本项目**完全支持 Windows**！以下是详细的配置步骤。

---

## ✅ 前置要求

- Windows 10 或 Windows 11
- 至少 4GB 内存（推荐 8GB+）
- 至少 10GB 可用磁盘空间

---

## 🚀 方法一：在 Windows 上直接运行（推荐）

### 第一步：安装 Node.js

1. 访问 Node.js 官网：https://nodejs.org/
2. 下载 **LTS 版本**（推荐 18.x 或 20.x）
   - 文件名类似：`node-v18.x.x-x64.msi`
3. 运行安装程序，一路点击"下一步"完成安装
4. 验证安装：
   ```cmd
   node --version
   npm --version
   ```

### 第二步：安装 pnpm

打开 **PowerShell** 或 **命令提示符 (CMD)**，执行：

```cmd
npm install -g pnpm
```

验证安装：
```cmd
pnpm --version
```

### 第三步：打开项目

1. 在 VS Code 中打开项目文件夹
2. 打开终端（快捷键：`` ` `` 或 Ctrl+Shift+`）
3. 确保终端显示在项目目录

### 第四步：安装依赖

```cmd
pnpm install
```

### 第五步：启动开发服务器

```cmd
pnpm dev
```

启动成功后，在浏览器打开：**http://localhost:5000**

---

## 🐧 方法二：使用 WSL 2（Windows Subsystem for Linux）

如果您想获得更好的 Linux 兼容性体验，可以使用 WSL 2。

### 第一步：启用 WSL

以**管理员身份**打开 PowerShell，执行：

```powershell
wsl --install
```

这会自动启用 WSL 并安装 Ubuntu。

### 第二步：重启电脑

安装完成后，**重启电脑**。

### 第三步：设置 Ubuntu

重启后，会自动打开 Ubuntu 终端：
1. 设置用户名和密码
2. 等待初始化完成

### 第四步：在 WSL 中配置项目

```bash
# 更新包管理器
sudo apt update && sudo apt upgrade -y

# 安装 Node.js 18
curl -fsSL https://deb.nodesource.com/setup_18.x | sudo -E bash -
sudo apt install -y nodejs

# 安装 pnpm
sudo npm install -g pnpm

# 进入项目目录（注意：WSL 中 Windows 磁盘在 /mnt/ 下）
cd /mnt/c/Users/您的用户名/Desktop/projects

# 安装依赖
pnpm install

# 启动项目
pnpm dev
```

---

## 📦 方法三：使用 Git Bash（最简单）

如果您已经安装了 Git for Windows，可以直接使用 Git Bash：

### 第一步：安装 Git for Windows

1. 访问：https://git-scm.com/download/win
2. 下载并安装 Git for Windows
3. 安装时选择"Use Git from Git Bash only"或"Use Git and optional Unix tools"

### 第二步：打开 Git Bash

在项目文件夹中，右键选择"Git Bash Here"

### 第三步：安装 Node.js（如果还没有）

从 https://nodejs.org/ 下载并安装

### 第四步：安装 pnpm 并运行项目

```bash
npm install -g pnpm
pnpm install
pnpm dev
```

---

## 🔧 常见问题解决

### 问题1：执行策略限制（PowerShell）

如果在 PowerShell 中遇到执行策略错误：

```powershell
# 以管理员身份打开 PowerShell，执行：
Set-ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### 问题2：端口被占用

如果 5000 端口被占用：

```cmd
# 查看占用端口的进程
netstat -ano | findstr :5000

# 结束进程（替换 <PID> 为实际的进程ID）
taskkill /PID <PID> /F
```

### 问题3：pnpm 命令找不到

```cmd
# 重新打开终端，或刷新环境变量
refreshenv

# 如果用的是 PowerShell：
$env:Path = [System.Environment]::GetEnvironmentVariable("Path","Machine") + ";" + [System.Environment]::GetEnvironmentVariable("Path","User")
```

### 问题4：依赖安装失败

```cmd
# 清除缓存重试
pnpm store prune
rmdir /s /q node_modules
del pnpm-lock.yaml
pnpm install
```

### 问题5：中文路径问题

如果项目路径包含中文字符，可能会有问题：

**建议**：将项目移动到纯英文路径，例如：
- `C:\projects\qq-ai-assistant`
- 而不是 `C:\用户\用户名\桌面\projects`

---

## 🎯 推荐方案总结

| 方案 | 难度 | 兼容性 | 推荐度 |
|------|------|--------|--------|
| **直接在 Windows 运行** | ⭐ 简单 | 好 | ⭐⭐⭐⭐⭐ |
| **Git Bash** | ⭐ 简单 | 很好 | ⭐⭐⭐⭐ |
| **WSL 2** | ⭐⭐⭐ 中等 | 最好 | ⭐⭐⭐ |

---

## 📱 可选：后端（Python）在 Windows 运行

### 第一步：安装 Python

1. 访问：https://www.python.org/downloads/
2. 下载 Python 3.10 或更高版本
3. **重要**：安装时勾选 "Add Python to PATH"

### 第二步：设置后端

打开命令提示符，进入 backend 目录：

```cmd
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

后端API文档：http://localhost:8080/docs

---

## 🎉 完成！

现在您可以在 Windows 上愉快地开发了！

**推荐用最简单的方式：直接在 Windows 上运行！**

---

## 📚 更多文档

- [LOCAL_SETUP_GUIDE.md](LOCAL_SETUP_GUIDE.md) - 通用本地配置指南
- [FULL_LOCAL_SETUP.md](FULL_LOCAL_SETUP.md) - 完整本地部署指南
- [README.md](README.md) - 项目首页

---

**有任何问题，随时问我！** 🚀
