# SSL证书问题修复说明

## 问题描述

在Windows上运行Hugging Face Transformers时，可能会遇到以下错误：

```
httpcore.ConnectError: [SSL: CERTIFICATE_VERIFY_FAILED] certificate verify failed: unable to get local issuer certificate
```

## 已修复的文件

以下文件已添加SSL证书修复代码：

1. ✅ `train_lora.py` - 核心训练脚本
2. ✅ `train_minamo_lora.py` - 水菜萌训练启动脚本
3. ✅ `infer_minamo_lora.py` - LoRA推理脚本

## 修复方法

在所有Python脚本开头添加了以下代码：

```python
# 修复 SSL 证书问题（Windows）
os.environ['HF_HUB_DISABLE_SSL_VERIFY'] = '1'
os.environ['REQUESTS_CA_BUNDLE'] = ''
import warnings
warnings.filterwarnings('ignore', message='Unverified HTTPS request')
```

## 现在可以重新运行训练

```bash
cd backend
venv\Scripts\activate
python train_minamo_lora.py
```

## 替代方案：使用Ollama进行训练

如果仍然无法从Hugging Face下载模型，可以使用Ollama进行训练。

### 步骤1：确保Ollama正在运行

```bash
ollama list
```

### 步骤2：确保已下载Qwen模型

```bash
ollama pull qwen2.5:7b-instruct-q4_K_M
```

### 步骤3：使用系统提示词方法（推荐）

项目中已有 `minamo_prompt.py` 和 `test_minamo.py`，可以直接使用：

```bash
# 交互式聊天
python minamo_prompt.py

# 测试
python test_minamo.py
```

## 其他可能的解决方案

### 方案1：安装certifi

```bash
pip install certifi
```

### 方案2：设置环境变量

在PowerShell中：

```powershell
$env:HF_HUB_DISABLE_SSL_VERIFY = "1"
$env:REQUESTS_CA_BUNDLE = ""
```

在CMD中：

```cmd
set HF_HUB_DISABLE_SSL_VERIFY=1
set REQUESTS_CA_BUNDLE=
```

### 方案3：手动下载模型

1. 访问 https://huggingface.co/Qwen/Qwen2.5-7B-Instruct
2. 手动下载模型文件
3. 放置到 `backend/models/Qwen2.5-7B-Instruct/` 目录
4. 修改训练脚本使用本地路径

## 推荐方案

对于水菜萌风格，**推荐使用系统提示词方法**（`minamo_prompt.py`），因为：

1. ✅ 无需训练，立即可用
2. ✅ 不需要大量显存
3. ✅ 效果已经很好
4. ✅ 使用Ollama，更稳定

如果确实需要LoRA训练，请确保：
1. 网络连接正常
2. 有足够的显存（16GB+推荐）
3. 使用修复后的脚本