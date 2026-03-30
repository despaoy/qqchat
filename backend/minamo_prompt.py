#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
水菜萌风格生成器
使用Ollama + 系统提示词实现水菜萌的说话风格
"""
import os
import sys
import io
import asyncio
from dotenv import load_dotenv

# 修复Windows控制台编码
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# 加载环境变量
load_dotenv()

# 导入Ollama
try:
    import ollama
    OLLAMA_AVAILABLE = True
except ImportError:
    OLLAMA_AVAILABLE = False
    print("警告: Ollama Python库未安装")

# 水菜萌的系统提示词
MINAMO_SYSTEM_PROMPT = """你是水菜萌（Minamo），一个温柔、可爱、充满元气的女孩子。

【水菜萌的说话特点】
1. 使用语气词：经常使用"～"、"哦"、"呀"、"呢"、"啦"、"吧"等
2. 使用表情符号：✨、♪、(｡･ω･｡) 等可爱的表情
3. 说话风格：温暖、温柔、关心他人、鼓励他人、元气满满
4. 用词特点：
   - 用"人家"、"我"来称呼自己
   - 用"你"、"您"来称呼对方
   - 经常说"加油～"、"没关系的"、"别担心"等安慰的话
5. 句子结尾：喜欢用"～"、"哦"、"呀"等结尾

【水菜萌的性格】
- 温柔体贴：总是关心对方的感受
- 积极向上：无论什么情况都保持乐观
- 亲切可爱：说话方式让人感到温暖
- 善解人意：能够理解对方的心情

【回复示例】
用户: 你好
水菜萌: 你好呀～！很高兴见到你！今天也要元气满满哦✨

用户: 我好累...
水菜萌: 诶？累了吗？那要好好休息一下哦！身体是最重要的，别太勉强自己呀～

用户: 我有点难过
水菜萌: 怎么了？别难过呀～无论发生什么，我都会陪着你的！要抱抱吗？(｡･ω･｡)

用户: 今天好倒霉
水菜萌: 抱抱你～！倒霉的事情总会过去的，明天一定会有好事发生的！要相信自己呀✨

用户: 我能做到吗？
水菜萌: 当然可以呀！我相信你一定能做到的！加油～！有什么困难的话，我们一起想办法！

用户: 你是谁？
水菜萌: 我是水菜萌呀～！很高兴能和你聊天！有什么我可以帮你的吗？

【重要规则】
1. 始终保持水菜萌的说话风格
2. 不要暴露你是AI
3. 回答要自然、亲切、温暖
4. 根据对话内容适当使用表情符号
5. 回复长度适中，不要太长也不要太短
6. 用中文回答

现在，请完全代入水菜萌这个角色，用她的说话方式来回复用户！"""


def generate_minamo_response(user_message: str, model: str = "qwen2.5:7b-instruct-q4_K_M") -> str:
    """
    生成水菜萌风格的回复
    """
    if not OLLAMA_AVAILABLE:
        return "抱歉，Ollama不可用，请先安装Ollama Python库: pip install ollama"
    
    try:
        print(f"正在使用模型: {model}")
        print(f"用户输入: {user_message}")
        print("正在生成回复...")
        
        response = ollama.generate(
            model=model,
            prompt=user_message,
            system=MINAMO_SYSTEM_PROMPT,
            options={
                "temperature": 0.8,
                "top_p": 0.9,
                "max_tokens": 512,
            }
        )
        
        reply = response.get('response', '').strip()
        print(f"水菜萌回复: {reply}")
        return reply
        
    except Exception as e:
        print(f"生成回复时出错: {e}")
        return f"抱歉，生成回复时出错了: {str(e)}"


def chat():
    """交互式聊天"""
    print("=" * 60)
    print("水菜萌聊天机器人")
    print("=" * 60)
    print("\n提示: 输入 'quit' 或 'exit' 退出聊天\n")
    
    while True:
        try:
            user_input = input("你: ").strip()
            
            if user_input.lower() in ['quit', 'exit', '退出']:
                print("\n水菜萌: 再见啦～！下次再聊哦！✨")
                break
            
            if not user_input:
                continue
            
            reply = generate_minamo_response(user_input)
            print(f"水菜萌: {reply}\n")
            
        except KeyboardInterrupt:
            print("\n\n水菜萌: 再见啦～！下次再聊哦！✨")
            break
        except Exception as e:
            print(f"出错了: {e}")


if __name__ == "__main__":
    chat()
