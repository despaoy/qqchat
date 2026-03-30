#!/usr/bin/env python3
"""
LoRA 训练脚本
使用 transformers + peft 进行 LoRA 微调
"""
import os
import json
import argparse
import logging
from datetime import datetime
from typing import List, Dict, Any

# 修复 SSL 证书问题（Windows）
os.environ['HF_HUB_DISABLE_SSL_VERIFY'] = '1'
os.environ['REQUESTS_CA_BUNDLE'] = ''
import warnings
warnings.filterwarnings('ignore', message='Unverified HTTPS request')

import torch
import transformers
from transformers import (
    AutoModelForCausalLM,
    AutoTokenizer,
    TrainingArguments,
    Trainer,
    DataCollatorForLanguageModeling,
    BitsAndBytesConfig
)
from peft import (
    LoraConfig,
    get_peft_model,
    prepare_model_for_kbit_training,
    PeftModel
)
from datasets import Dataset, load_dataset

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def load_training_data(data_path: str) -> Dataset:
    """加载训练数据"""
    logger.info(f"加载训练数据: {data_path}")
    
    with open(data_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    # 转换为数据集格式
    formatted_data = []
    for item in data:
        conversations = item.get("conversations", [])
        if len(conversations) >= 2:
            # 构建对话文本
            text = ""
            for conv in conversations:
                role = conv.get("from", "")
                value = conv.get("value", "")
                if role == "human":
                    text += f"User: {value}\n"
                elif role == "gpt":
                    text += f"Assistant: {value}\n"
            formatted_data.append({"text": text})
    
    logger.info(f"加载了 {len(formatted_data)} 条训练数据")
    return Dataset.from_list(formatted_data)

def tokenize_function(examples, tokenizer, max_length=512):
    """tokenize 数据"""
    return tokenizer(
        examples["text"],
        padding="max_length",
        truncation=True,
        max_length=max_length,
        return_tensors=None
    )

def train_lora(
    model_name: str,
    data_path: str,
    output_dir: str,
    lora_r: int = 8,
    lora_alpha: int = 32,
    lora_dropout: float = 0.05,
    learning_rate: float = 2e-4,
    batch_size: int = 4,
    num_train_epochs: int = 3,
    max_length: int = 512
):
    """训练 LoRA 模型"""
    
    # 创建输出目录
    os.makedirs(output_dir, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    run_dir = os.path.join(output_dir, f"lora_{timestamp}")
    os.makedirs(run_dir, exist_ok=True)
    
    logger.info("=" * 50)
    logger.info("LoRA 训练配置")
    logger.info(f"模型: {model_name}")
    logger.info(f"数据: {data_path}")
    logger.info(f"输出: {run_dir}")
    logger.info(f"LoRA R: {lora_r}")
    logger.info(f"LoRA Alpha: {lora_alpha}")
    logger.info(f"学习率: {learning_rate}")
    logger.info(f"批次大小: {batch_size}")
    logger.info(f"训练轮数: {num_train_epochs}")
    logger.info("=" * 50)
    
    # 加载 tokenizer
    logger.info("加载 tokenizer...")
    tokenizer = AutoTokenizer.from_pretrained(model_name)
    tokenizer.pad_token = tokenizer.eos_token
    
    # 配置 4-bit 量化
    bnb_config = BitsAndBytesConfig(
        load_in_4bit=True,
        bnb_4bit_use_double_quant=True,
        bnb_4bit_quant_type="nf4",
        bnb_4bit_compute_dtype=torch.bfloat16
    )
    
    # 加载模型
    logger.info("加载模型...")
    model = AutoModelForCausalLM.from_pretrained(
        model_name,
        quantization_config=bnb_config,
        device_map="auto",
        trust_remote_code=True,
        torch_dtype=torch.bfloat16
    )
    
    # 准备模型用于 4-bit 训练
    model = prepare_model_for_kbit_training(model)
    
    # 配置 LoRA
    lora_config = LoraConfig(
        r=lora_r,
        lora_alpha=lora_alpha,
        target_modules=["q_proj", "k_proj", "v_proj", "o_proj"],
        lora_dropout=lora_dropout,
        bias="none",
        task_type="CAUSAL_LM"
    )
    
    # 获取 PEFT 模型
    model = get_peft_model(model, lora_config)
    model.print_trainable_parameters()
    
    # 加载和处理数据
    logger.info("处理训练数据...")
    dataset = load_training_data(data_path)
    tokenized_dataset = dataset.map(
        lambda x: tokenize_function(x, tokenizer, max_length),
        batched=True,
        remove_columns=["text"]
    )
    
    # 数据整理器
    data_collator = DataCollatorForLanguageModeling(
        tokenizer=tokenizer,
        mlm=False
    )
    
    # 训练参数
    training_args = TrainingArguments(
        output_dir=run_dir,
        per_device_train_batch_size=batch_size,
        learning_rate=learning_rate,
        num_train_epochs=num_train_epochs,
        weight_decay=0.01,
        logging_steps=10,
        save_strategy="epoch",
        fp16=True,
        gradient_accumulation_steps=4,
        report_to="none"
    )
    
    # 训练器
    trainer = Trainer(
        model=model,
        args=training_args,
        train_dataset=tokenized_dataset,
        data_collator=data_collator
    )
    
    # 开始训练
    logger.info("开始训练...")
    trainer.train()
    
    # 保存模型
    logger.info(f"保存 LoRA 模型到: {run_dir}")
    model.save_pretrained(run_dir)
    tokenizer.save_pretrained(run_dir)
    
    # 保存训练配置
    config = {
        "model_name": model_name,
        "data_path": data_path,
        "lora_r": lora_r,
        "lora_alpha": lora_alpha,
        "lora_dropout": lora_dropout,
        "learning_rate": learning_rate,
        "batch_size": batch_size,
        "num_train_epochs": num_train_epochs,
        "max_length": max_length,
        "trained_at": timestamp
    }
    
    with open(os.path.join(run_dir, "training_config.json"), "w", encoding="utf-8") as f:
        json.dump(config, f, ensure_ascii=False, indent=2)
    
    logger.info("训练完成！")
    return run_dir

def main():
    parser = argparse.ArgumentParser(description="LoRA 训练脚本")
    parser.add_argument("--model", type=str, default="Qwen/Qwen2.5-7B-Instruct", 
                        help="基础模型名称")
    parser.add_argument("--data", type=str, required=True,
                        help="训练数据路径 (JSON格式)")
    parser.add_argument("--output", type=str, default="./lora_models",
                        help="输出目录")
    parser.add_argument("--lora_r", type=int, default=8,
                        help="LoRA R 参数")
    parser.add_argument("--lora_alpha", type=int, default=32,
                        help="LoRA Alpha 参数")
    parser.add_argument("--lr", type=float, default=2e-4,
                        help="学习率")
    parser.add_argument("--batch_size", type=int, default=4,
                        help="批次大小")
    parser.add_argument("--epochs", type=int, default=3,
                        help="训练轮数")
    parser.add_argument("--max_length", type=int, default=512,
                        help="最大序列长度")
    
    args = parser.parse_args()
    
    train_lora(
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

if __name__ == "__main__":
    main()
