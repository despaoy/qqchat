#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
手动下载 Qwen2.5-3B-Instruct 模型
"""

import os
import sys
import io
import ssl
import urllib3

# 设置标准输出编码为 UTF-8
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

# 彻底禁用 SSL 验证
os.environ['HF_HUB_DISABLE_SSL_VERIFY'] = '1'
os.environ['REQUESTS_CA_BUNDLE'] = ''
os.environ['CURL_CA_BUNDLE'] = ''

# 禁用 urllib3 警告
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# 禁用所有 SSL 验证（最彻底的方法）
try:
    _create_unverified_https_context = ssl._create_unverified_context
except AttributeError:
    pass
else:
    ssl._create_default_https_context = _create_unverified_https_context

import warnings
warnings.filterwarnings('ignore', message='Unverified HTTPS request')

from huggingface_hub import snapshot_download

def main():
    model_name = "Qwen/Qwen2.5-3B-Instruct"
    local_dir = "./models/Qwen2.5-3B-Instruct"
    
    print("=" * 70)
    print("Downloading Qwen2.5-3B-Instruct model")
    print("=" * 70)
    print(f"Model: {model_name}")
    print(f"Save to: {local_dir}")
    print("=" * 70)
    print()
    
    try:
        snapshot_download(
            repo_id=model_name,
            local_dir=local_dir,
            local_dir_use_symlinks=False,
            max_workers=4
        )
        
        print()
        print("=" * 70)
        print("Download complete!")
        print(f"Model saved to: {local_dir}")
        print("=" * 70)
        print()
        print("Now you can run training:")
        print("   python train_minamo_lora_3b.py --model ./models/Qwen2.5-3B-Instruct")
        print()
        
    except Exception as e:
        print()
        print("=" * 70)
        print("Download failed!")
        print("=" * 70)
        print(f"Error: {e}")
        print()
        print("Suggestions:")
        print("   1. Check network connection")
        print("   2. Or use system prompt method: python minamo_prompt.py")
        print("=" * 70)
        print()
        sys.exit(1)

if __name__ == "__main__":
    main()
