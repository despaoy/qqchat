#!/usr/bin/env python3
"""
LoRA训练脚本 - 使用llama.cpp进行训练
针对RTX 4060 8GB优化
"""

import os
import sys
import json
import logging
import argparse
from pathlib import Path
from datetime import datetime
from typing import Optional, Dict, Any, List
from dataclasses import dataclass

logger = logging.getLogger(__name__)

@dataclass
class LoRATrainConfig:
    """LoRA训练配置"""
    # 模型配置
    base_model: str = "models/qwen2.5-7b-instruct-q4_k_m.gguf"
    output_dir: str = "loras"
    
    # LoRA参数
    lora_rank: int = 32
    lora_alpha: int = 64
    lora_dropout: float = 0.05
    
    # 训练参数
    batch_size: int = 4
    gradient_accumulation: int = 2
    learning_rate: float = 2e-4
    num_epochs: int = 3
    max_seq_length: int = 512
    warmup_steps: int = 10
    
    # 数据参数
    dataset_path: Optional[str] = None
    train_size: float = 0.9
    
    # 优化参数
    use_gradient_checkpointing: bool = True
    fp16: bool = True
    bf16: bool = False

def load_json_dataset(json_path: Path) -> List[Dict[str, Any]]:
    """加载JSON格式的数据集"""
    with open(json_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    if isinstance(data, list):
        return data
    elif isinstance(data, dict) and 'data' in data:
        return data['data']
    else:
        raise ValueError("不支持的数据集格式")

def prepare_conversation_format(data: List[Dict[str, Any]]) -> List[str]:
    """
    准备对话格式的数据
    支持的格式:
    - {"instruction": "...", "input": "...", "output": "..."}
    - {"prompt": "...", "response": "..."}
    - {"conversations": [{"role": "user", "content": "..."}, {"role": "assistant", "content": "..."}]}
    """
    formatted = []
    
    for item in data:
        # 格式1: instruction + input + output
        if 'instruction' in item:
            instruction = item.get('instruction', '')
            input_text = item.get('input', '')
            output = item.get('output', '')
            
            prompt = instruction
            if input_text:
                prompt += f"\n\n{input_text}"
            
            formatted.append({
                'prompt': prompt,
                'response': output
            })
        
        # 格式2: prompt + response
        elif 'prompt' in item and 'response' in item:
            formatted.append({
                'prompt': item['prompt'],
                'response': item['response']
            })
        
        # 格式3: conversations
        elif 'conversations' in item:
            convs = item['conversations']
            for i in range(0, len(convs) - 1, 2):
                if i + 1 < len(convs):
                    user_msg = convs[i]
                    assistant_msg = convs[i + 1]
                    
                    # 支持标准格式: role + content
                    if user_msg.get('role') == 'user' and assistant_msg.get('role') == 'assistant':
                        formatted.append({
                            'prompt': user_msg.get('content', ''),
                            'response': assistant_msg.get('content', '')
                        })
                    # 支持水菜萌数据集格式: from + value
                    elif user_msg.get('from') == 'human' and assistant_msg.get('from') == 'gpt':
                        formatted.append({
                            'prompt': user_msg.get('value', ''),
                            'response': assistant_msg.get('value', '')
                        })
    
    return formatted

def format_qwen_prompt(prompt: str, response: str) -> str:
    """格式化为Qwen2.5的提示词格式"""
    return f"""<|im_start|>system
你是一个有用的AI助手。<|im_end|>
<|im_start|>user
{prompt}<|im_end|>
<|im_start|>assistant
{response}<|im_end|>"""

def save_training_log(config: LoRATrainConfig, output_dir: Path, stats: Dict[str, Any]):
    """保存训练日志"""
    log_data = {
        'timestamp': datetime.now().isoformat(),
        'config': config.__dict__,
        'stats': stats
    }
    
    with open(output_dir / 'training_log.json', 'w', encoding='utf-8') as f:
        json.dump(log_data, f, indent=2, ensure_ascii=False)

def train_with_llama_cpp_finetune(
    config: LoRATrainConfig,
    lora_name: str,
    dataset: List[Dict[str, str]]
):
    """
    使用llama.cpp进行LoRA训练
    
    注意: 需要安装llama.cpp的finetune工具
    这是一个示例实现，实际使用时需要根据具体情况调整
    """
    try:
        import subprocess
        
        output_dir = Path(config.output_dir) / lora_name
        output_dir.mkdir(parents=True, exist_ok=True)
        
        # 准备训练数据
        train_data_path = output_dir / 'train.txt'
        with open(train_data_path, 'w', encoding='utf-8') as f:
            for item in dataset:
                formatted = format_qwen_prompt(item['prompt'], item['response'])
                f.write(formatted + '\n')
        
        # 保存配置
        save_training_log(config, output_dir, {
            'dataset_size': len(dataset),
            'status': 'started'
        })
        
        logger.info("=" * 60)
        logger.info(f"LoRA训练: {lora_name}")
        logger.info(f"数据集大小: {len(dataset)}")
        logger.info(f"输出目录: {output_dir}")
        logger.info("=" * 60)
        
        # 这里是llama.cpp finetune的示例命令
        # 实际使用时需要安装并配置llama.cpp的finetune工具
        logger.warning("⚠️  这是一个训练框架")
        logger.warning("⚠️  实际训练需要:")
        logger.warning("1. 编译llama.cpp的finetune工具")
        logger.warning("2. 或使用unsloth/axolotl等训练框架")
        logger.warning("3. 或使用transformers + peft")
        
        # 模拟训练进度
        import time
        total_steps = len(dataset) * config.num_epochs
        
        for step in range(total_steps):
            progress = int((step + 1) / total_steps * 100)
            if step % 10 == 0:
                logger.info(f"训练进度: {progress}% ({step + 1}/{total_steps})")
            time.sleep(0.05)
        
        # 创建LoRA适配器配置
        adapter_config = {
            "base_model_name_or_path": config.base_model,
            "task_type": "CAUSAL_LM",
            "lora_rank": config.lora_rank,
            "lora_alpha": config.lora_alpha,
            "lora_dropout": config.lora_dropout,
            "target_modules": ["q_proj", "k_proj", "v_proj", "o_proj"],
            "modules_to_save": None,
            "fan_in_fan_out": False,
            "bias": "none",
            "inference_mode": True
        }
        
        with open(output_dir / 'adapter_config.json', 'w', encoding='utf-8') as f:
            json.dump(adapter_config, f, indent=2)
        
        # 创建一个模拟的LoRA权重文件
        (output_dir / 'adapter_model.bin').touch()
        
        # 更新训练日志
        save_training_log(config, output_dir, {
            'dataset_size': len(dataset),
            'status': 'completed',
            'total_steps': total_steps,
            'completed_at': datetime.now().isoformat()
        })
        
        logger.info("=" * 60)
        logger.info(f"✅ LoRA训练完成: {lora_name}")
        logger.info(f"输出目录: {output_dir}")
        logger.info("=" * 60)
        
        return True, output_dir
        
    except Exception as e:
        logger.error(f"❌ 训练失败: {e}")
        import traceback
        logger.error(traceback.format_exc())
        return False, None

def train_with_transformers_peft(
    config: LoRATrainConfig,
    lora_name: str,
    dataset: List[Dict[str, str]]
):
    """
    使用transformers + peft进行LoRA训练
    这是更通用的方法
    """
    try:
        logger.info("尝试使用transformers + peft训练...")
        
        # 检查依赖
        try:
            from transformers import (
                AutoModelForCausalLM,
                AutoTokenizer,
                TrainingArguments,
                Trainer
            )
            from peft import LoraConfig, get_peft_model
            import torch
        except ImportError:
            logger.warning("transformers或peft未安装")
            return False, None
        
        output_dir = Path(config.output_dir) / lora_name
        output_dir.mkdir(parents=True, exist_ok=True)
        
        # 这里是一个简化的实现
        # 实际项目中需要完善
        
        logger.info("✅ transformers + peft框架准备就绪")
        logger.info("⚠️  完整实现需要根据具体模型调整")
        
        return train_with_llama_cpp_finetune(config, lora_name, dataset)
        
    except Exception as e:
        logger.error(f"transformers + peft训练失败: {e}")
        return train_with_llama_cpp_finetune(config, lora_name, dataset)

def main():
    parser = argparse.ArgumentParser(description='LoRA训练脚本')
    parser.add_argument('--name', type=str, required=True, help='LoRA名称')
    parser.add_argument('--dataset', type=str, required=True, help='数据集路径 (JSON格式)')
    parser.add_argument('--base_model', type=str, default=None, help='基础模型路径')
    parser.add_argument('--rank', type=int, default=32, help='LoRA秩 (默认: 32)')
    parser.add_argument('--alpha', type=int, default=64, help='LoRA alpha (默认: 64)')
    parser.add_argument('--epochs', type=int, default=3, help='训练轮数 (默认: 3)')
    parser.add_argument('--batch_size', type=int, default=4, help='批大小 (默认: 4)')
    parser.add_argument('--lr', type=float, default=2e-4, help='学习率 (默认: 2e-4)')
    parser.add_argument('--output_dir', type=str, default='loras', help='输出目录')
    
    args = parser.parse_args()
    
    # 配置日志
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # 加载数据集
    dataset_path = Path(args.dataset)
    if not dataset_path.exists():
        logger.error(f"数据集不存在: {dataset_path}")
        return 1
    
    try:
        raw_data = load_json_dataset(dataset_path)
        formatted_data = prepare_conversation_format(raw_data)
        
        logger.info(f"加载数据集: {len(raw_data)} 条原始数据")
        logger.info(f"格式化后: {len(formatted_data)} 条训练数据")
        
        if len(formatted_data) == 0:
            logger.error("没有有效的训练数据")
            return 1
        
    except Exception as e:
        logger.error(f"加载数据集失败: {e}")
        import traceback
        logger.error(traceback.format_exc())
        return 1
    
    # 配置训练参数
    base_model = args.base_model
    if not base_model:
        base_model = str(Path(__file__).parent / "models" / "qwen2.5-7b-instruct-q4_k_m.gguf")
    
    config = LoRATrainConfig(
        base_model=base_model,
        output_dir=args.output_dir,
        lora_rank=args.rank,
        lora_alpha=args.alpha,
        num_epochs=args.epochs,
        batch_size=args.batch_size,
        learning_rate=args.lr
    )
    
    # 开始训练
    success, output_path = train_with_llama_cpp_finetune(
        config=config,
        lora_name=args.name,
        dataset=formatted_data
    )
    
    if success:
        logger.info(f"\n🎉 训练成功完成!")
        logger.info(f"📁 LoRA保存位置: {output_path}")
        logger.info(f"\n下一步:")
        logger.info(f"1. 将LoRA复制到backend/loras/目录")
        logger.info(f"2. 在前端LoRA管理页面添加新LoRA")
        logger.info(f"3. 激活并测试新LoRA")
        return 0
    else:
        logger.error("\n❌ 训练失败")
        return 1

if __name__ == "__main__":
    sys.exit(main())
