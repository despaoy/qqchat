#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
水菜萌风格 LoRA 训练脚本 (3B模型版本 - 8GB显存友好)
使用 Qwen/Qwen2.5-3B-Instruct 模型
"""

import os
import sys
import io
import warnings
import argparse
from pathlib import Path

# 设置标准输出编码为 UTF-8
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

# 禁用 SSL 验证（解决 Windows 上的 SSL 错误）
os.environ['HF_HUB_DISABLE_SSL_VERIFY'] = '1'
os.environ['REQUESTS_CA_BUNDLE'] = ''
warnings.filterwarnings('ignore', message='Unverified HTTPS request')

# 添加项目根目录
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# 导入训练函数
from train_lora_v2 import train_lora

def main():
    print("=" * 70)
    print("Minamo Style LoRA Training (3B Model - 8GB VRAM Friendly)")
    print("=" * 70)
    
    # 解析命令行参数
    parser = argparse.ArgumentParser(description='Minamo Style LoRA Training')
    parser.add_argument('--model', type=str, default='./models/Qwen2.5-3B-Instruct', 
                       help='Model name or path (default: ./models/Qwen2.5-3B-Instruct)')
    parser.add_argument('--data', type=str, default='./data/minamo_training_final.json',
                       help='Training data path (default: ./data/minamo_training_final.json)')
    parser.add_argument('--output', type=str, default='./lora_models',
                       help='Output directory (default: ./lora_models)')
    parser.add_argument('--lora_r', type=int, default=8,
                       help='LoRA R (default: 8)')
    parser.add_argument('--lora_alpha', type=int, default=16,
                       help='LoRA Alpha (default: 16)')
    parser.add_argument('--lr', type=float, default=5e-05,
                       help='Learning rate (default: 5e-05)')
    parser.add_argument('--batch_size', type=int, default=2,
                       help='Batch size (default: 2)')
    parser.add_argument('--epochs', type=int, default=3,
                       help='Number of training epochs (default: 3)')
    parser.add_argument('--max_length', type=int, default=512,
                       help='Max sequence length (default: 512)')
    
    args = parser.parse_args()
    
    # 打印配置
    print(f"Model: {args.model}")
    print(f"Data: {args.data}")
    print(f"Output: {args.output}")
    print(f"LoRA R: {args.lora_r}")
    print(f"LoRA Alpha: {args.lora_alpha}")
    print(f"Learning Rate: {args.lr}")
    print(f"Batch Size: {args.batch_size}")
    print(f"Epochs: {args.epochs}")
    print(f"Max Length: {args.max_length}")
    print("=" * 70)
    
    print()
    print("3B Model Advantages:")
    print("   - Low VRAM usage, perfect for 8GB GPU")
    print("   - Fast training speed")
    print("   - Uses local model, no download needed")
    print("=" * 70)
    print()
    
    try:
        # 开始训练
        output_path = train_lora(
            model_name=args.model,
            data_path=args.data,
            output_dir=args.output,
            lora_r=args.lora_r,
            lora_alpha=args.lora_alpha,
            learning_rate=args.lr,
            batch_size=args.batch_size,
            num_train_epochs=args.epochs,
            max_length=args.max_length
        )
        
        print()
        print("=" * 70)
        print("Training Success!")
        print(f"LoRA model saved to: {output_path}")
        print("=" * 70)
        print()
        print("Usage:")
        print(f"   Run python infer_minamo_lora.py --model {args.model} --lora {output_path}")
        print()
        
    except Exception as e:
        print()
        print("=" * 70)
        print("Training Failed!")
        print("=" * 70)
        print(f"Error: {e}")
        print()
        print("Suggestions:")
        print("   1. Use minamo_prompt.py (no training needed, works immediately)")
        print("   2. Check model files are complete")
        print("   3. Ensure you have enough disk space")
        print("=" * 70)
        print()
        sys.exit(1)

if __name__ == "__main__":
    main()
