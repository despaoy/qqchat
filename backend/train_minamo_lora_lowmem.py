#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
水菜萌 LoRA 训练启动脚本（低显存版本）
使用 transformers + peft 框架，针对低显存GPU优化
"""
import sys
import os
import io

# 修复 Windows 控制台编码问题
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

# 修复 SSL 证书问题（Windows）
os.environ['HF_HUB_DISABLE_SSL_VERIFY'] = '1'
os.environ['REQUESTS_CA_BUNDLE'] = ''
import warnings
warnings.filterwarnings('ignore', message='Unverified HTTPS request')

# 添加当前目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from train_lora_v2 import train_lora
import argparse

def main():
    parser = argparse.ArgumentParser(description="水菜萌风格 LoRA 训练（低显存版）")
    
    # 模型配置
    parser.add_argument("--model", type=str, 
                        default="./models/Qwen2.5-7B-Instruct",
                        help="基础模型名称或路径 (Hugging Face或本地路径)")
    
    # 数据配置
    parser.add_argument("--data", type=str, 
                        default="./data/minamo_training_final.json",
                        help="训练数据路径")
    
    # 输出配置
    parser.add_argument("--output", type=str, 
                        default="./lora_models",
                        help="LoRA模型输出目录")
    
    # LoRA参数（降低显存使用）
    parser.add_argument("--lora_r", type=int, default=8,
                        help="LoRA秩 (推荐 4-16，越小越省显存)")
    parser.add_argument("--lora_alpha", type=int, default=16,
                        help="LoRA Alpha (通常是 r 的 2 倍)")
    parser.add_argument("--lora_dropout", type=float, default=0.1,
                        help="LoRA Dropout")
    
    # 训练参数（降低显存使用）
    parser.add_argument("--lr", type=float, default=1e-4,
                        help="学习率（稍小一点更稳定）")
    parser.add_argument("--batch_size", type=int, default=1,
                        help="批次大小 (1 最省显存)")
    parser.add_argument("--epochs", type=int, default=3,
                        help="训练轮数")
    parser.add_argument("--max_length", type=int, default=512,
                        help="最大序列长度 (越小越省显存)")
    
    args = parser.parse_args()
    
    print("=" * 60)
    print("水菜萌风格 LoRA 训练 (低显存优化版)")
    print("=" * 60)
    print(f"模型: {args.model}")
    print(f"数据: {args.data}")
    print(f"输出: {args.output}")
    print(f"LoRA R: {args.lora_r}")
    print(f"LoRA Alpha: {args.lora_alpha}")
    print(f"学习率: {args.lr}")
    print(f"批次大小: {args.batch_size}")
    print(f"训练轮数: {args.epochs}")
    print(f"最大序列长度: {args.max_length}")
    print("=" * 60)
    print()
    
    # 检查数据文件是否存在
    if not os.path.exists(args.data):
        print(f"错误: 训练数据文件不存在: {args.data}")
        print("请先运行 format_training_data.py 生成训练数据")
        return
    
    # 提示用户关于显存的注意事项
    print("⚠️  低显存模式说明：")
    print("   - 已降低 batch_size 和 max_length 以节省显存")
    print("   - 如果仍然显存不足，请尝试：")
    print("     1. 进一步减小 max_length（如 256）")
    print("     2. 或者使用 Ollama + 系统提示词方法（推荐）")
    print()
    print("💡 推荐：使用 minamo_prompt.py 可以立即体验水菜萌风格！")
    print()
    
    # 开始训练
    try:
        output_path = train_lora(
            model_name=args.model,
            data_path=args.data,
            output_dir=args.output,
            lora_r=args.lora_r,
            lora_alpha=args.lora_alpha,
            lora_dropout=args.lora_dropout,
            learning_rate=args.lr,
            batch_size=args.batch_size,
            num_train_epochs=args.epochs,
            max_length=args.max_length
        )
        
        print()
        print("=" * 60)
        print("训练完成！")
        print(f"LoRA 模型已保存到: {output_path}")
        print("=" * 60)
        
    except Exception as e:
        print()
        print("=" * 60)
        print("❌ 训练出错！")
        print("=" * 60)
        print(f"错误信息: {e}")
        print()
        print("💡 建议解决方案：")
        print("   1. 使用 minamo_prompt.py (无需训练，立即可用)")
        print("   2. 或者购买/使用更大显存的GPU")
        print("=" * 60)
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()