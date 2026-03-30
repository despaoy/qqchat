#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
水菜萌 LoRA 模型推理脚本
加载训练好的 LoRA 模型进行对话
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

import torch
from transformers import (
    AutoModelForCausalLM,
    AutoTokenizer,
    GenerationConfig,
    BitsAndBytesConfig
)
from peft import PeftModel

class MinamoLoRAInference:
    def __init__(
        self,
        base_model_name: str,
        lora_model_path: str,
        device: str = "cuda" if torch.cuda.is_available() else "cpu"
    ):
        """
        初始化水菜萌 LoRA 推理模型
        
        Args:
            base_model_name: 基础模型名称 (Hugging Face)
            lora_model_path: LoRA 模型路径
            device: 设备 (cuda/cpu)
        """
        self.base_model_name = base_model_name
        self.lora_model_path = lora_model_path
        self.device = device
        
        print(f"使用设备: {self.device}")
        print(f"加载基础模型: {base_model_name}")
        print(f"加载 LoRA 模型: {lora_model_path}")
        
        # 加载 tokenizer
        self.tokenizer = AutoTokenizer.from_pretrained(base_model_name)
        self.tokenizer.pad_token = self.tokenizer.eos_token
        
        # 配置 4-bit 量化
        bnb_config = BitsAndBytesConfig(
            load_in_4bit=True,
            bnb_4bit_use_double_quant=True,
            bnb_4bit_quant_type="nf4",
            bnb_4bit_compute_dtype=torch.bfloat16
        )
        
        # 加载基础模型
        self.base_model = AutoModelForCausalLM.from_pretrained(
            base_model_name,
            quantization_config=bnb_config,
            device_map="auto",
            trust_remote_code=True,
            torch_dtype=torch.bfloat16
        )
        
        # 加载 LoRA 模型
        print("合并 LoRA 权重...")
        self.model = PeftModel.from_pretrained(
            self.base_model,
            lora_model_path
        )
        
        # 合并权重并卸载 LoRA 适配器以提高推理速度
        self.model = self.model.merge_and_unload()
        
        # 设置生成配置
        self.generation_config = GenerationConfig(
            temperature=0.8,
            top_p=0.9,
            top_k=40,
            num_beams=1,
            do_sample=True,
            max_new_tokens=512,
            pad_token_id=self.tokenizer.eos_token_id
        )
        
        print("模型加载完成！")
    
    def generate_response(
        self,
        user_message: str,
        system_prompt: str = None,
        **kwargs
    ) -> str:
        """
        生成水菜萌风格的回复
        
        Args:
            user_message: 用户消息
            system_prompt: 可选的系统提示词
            **kwargs: 其他生成参数
            
        Returns:
            生成的回复
        """
        # 构建提示词
        if system_prompt:
            prompt = f"{system_prompt}\n\nUser: {user_message}\nAssistant:"
        else:
            prompt = f"User: {user_message}\nAssistant:"
        
        # Tokenize
        inputs = self.tokenizer(
            prompt,
            return_tensors="pt",
            truncation=True,
            max_length=2048
        ).to(self.device)
        
        # 生成
        with torch.no_grad():
            outputs = self.model.generate(
                **inputs,
                generation_config=self.generation_config,
                **kwargs
            )
        
        # 解码
        full_response = self.tokenizer.decode(outputs[0], skip_special_tokens=True)
        
        # 提取 Assistant 的回复
        assistant_response = full_response.split("Assistant:")[-1].strip()
        
        return assistant_response
    
    def chat(self):
        """交互式聊天"""
        print("\n" + "=" * 60)
        print("水菜萌 LoRA 聊天模式")
        print("输入 'quit' 或 'exit' 退出")
        print("=" * 60 + "\n")
        
        while True:
            try:
                user_input = input("你: ").strip()
                
                if user_input.lower() in ["quit", "exit", "退出"]:
                    print("再见～ ✨")
                    break
                
                if not user_input:
                    continue
                
                print("水菜萌: ", end="", flush=True)
                response = self.generate_response(user_input)
                print(response)
                print()
                
            except KeyboardInterrupt:
                print("\n\n再见～ ✨")
                break
            except Exception as e:
                print(f"出错了: {e}")
                import traceback
                traceback.print_exc()


def main():
    import argparse
    
    parser = argparse.ArgumentParser(description="水菜萌 LoRA 推理")
    parser.add_argument("--base-model", type=str,
                        default="Qwen/Qwen2.5-7B-Instruct",
                        help="基础模型名称")
    parser.add_argument("--lora-path", type=str, required=True,
                        help="LoRA 模型路径")
    parser.add_argument("--chat", action="store_true",
                        help="进入交互式聊天模式")
    parser.add_argument("--test", action="store_true",
                        help="运行测试")
    
    args = parser.parse_args()
    
    # 初始化模型
    inference = MinamoLoRAInference(
        base_model_name=args.base_model,
        lora_model_path=args.lora_path
    )
    
    if args.chat:
        inference.chat()
    elif args.test:
        # 运行测试
        test_messages = [
            "你好呀！",
            "今天天气怎么样？",
            "能给我讲个笑话吗？",
            "我今天有点不开心..."
        ]
        
        print("\n" + "=" * 60)
        print("测试水菜萌 LoRA 模型")
        print("=" * 60 + "\n")
        
        for msg in test_messages:
            print(f"你: {msg}")
            response = inference.generate_response(msg)
            print(f"水菜萌: {response}")
            print()
    else:
        print("请使用 --chat 进入聊天模式，或 --test 运行测试")


if __name__ == "__main__":
    main()