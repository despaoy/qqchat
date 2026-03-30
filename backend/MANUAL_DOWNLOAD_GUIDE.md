# Qwen2.5-3B-Instruct 手动下载指南

## 📥 方法一：使用 huggingface-cli 下载（推荐）

### 1. 安装 huggingface_hub

```bash
cd backend
venv\Scripts\activate
pip install huggingface_hub
```

### 2. 设置环境变量并下载

```powershell
# 设置 SSL 禁用
$env:HF_HUB_DISABLE_SSL_VERIFY = "1"
$env:REQUESTS_CA_BUNDLE = ""

# 使用 huggingface-cli 下载
huggingface-cli download Qwen/Qwen2.5-3B-Instruct --local-dir ./models/Qwen2.5-3B-Instruct --local-dir-use-symlinks False
```

---

## 📥 方法二：使用 Python 脚本下载

创建下载脚本 `download_model.py`：

```python
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
手动下载 Qwen2.5-3B-Instruct 模型
"""

import os
import sys

# 禁用 SSL 验证
os.environ['HF_HUB_DISABLE_SSL_VERIFY'] = '1'
os.environ['REQUESTS_CA_BUNDLE'] = ''
import warnings
warnings.filterwarnings('ignore', message='Unverified HTTPS request')

from huggingface_hub import snapshot_download

def main():
    model_name = "Qwen/Qwen2.5-3B-Instruct"
    local_dir = "./models/Qwen2.5-3B-Instruct"
    
    print(f"正在下载模型: {model_name}")
    print(f"保存到: {local_dir}")
    print()
    
    try:
        snapshot_download(
            repo_id=model_name,
            local_dir=local_dir,
            local_dir_use_symlinks=False,
            max_workers=4
        )
        
        print()
        print("✅ 下载完成！")
        print(f"模型保存在: {local_dir}")
        print()
        print("现在可以运行训练了:")
        print("python train_minamo_lora_3b.py --model ./models/Qwen2.5-3B-Instruct")
        
    except Exception as e:
        print(f"❌ 下载失败: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
```

运行：

```bash
cd backend
venv\Scripts\activate
python download_model.py
```

---

## 📥 方法三：使用浏览器直接下载（如果上面都不行）

访问：https://huggingface.co/Qwen/Qwen2.5-3B-Instruct

手动下载以下文件到 `./models/Qwen2.5-3B-Instruct/：

必需文件：
- config.json
- generation_config.json
- tokenizer.json
- tokenizer_config.json
- vocab.json
- merges.txt
- model.safetensors.index.json
- model-00001-of-00002.safetensors
- model-00002-of-00002.safetensors

---

## 🎯 下载完成后

修改训练命令使用本地模型：

```bash
python train_minamo_lora_3b.py --model ./models/Qwen2.5-3B-Instruct
```
