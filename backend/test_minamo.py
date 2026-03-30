#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试水菜萌风格回复
"""
import sys
import io
import asyncio

# 修复Windows控制台编码
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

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


async def test_minamo():
    """测试水菜萌风格"""
    print("=" * 60)
    print("水菜萌风格测试")
    print("=" * 60)
    
    if not OLLAMA_AVAILABLE:
        print("\n错误: Ollama Python库未安装")
        print("请运行: pip install ollama")
        return
    
    test_messages = [
        "你好！",
        "我有点难过...",
        "今天天气怎么样？",
        "我能做到吗？",
        "谢谢你"
    ]
    
    print(f"\n测试消息数: {len(test_messages)}")
    print("使用模型: qwen2.5:7b-instruct-q4_K_M")
    print("\n" + "=" * 60)
    
    for i, message in enumerate(test_messages, 1):
        print(f"\n[{i}/{len(test_messages)}] 测试...")
        print(f"你: {message}")
        
        try:
            response = ollama.generate(
                model="qwen2.5:7b-instruct-q4_K_M",
                prompt=message,
                system=MINAMO_SYSTEM_PROMPT,
                options={
                    "temperature": 0.8,
                    "top_p": 0.9,
                    "max_tokens": 256,
                }
            )
            
            reply = response.get('response', '').strip()
            print(f"水菜萌: {reply}")
            
        except Exception as e:
            print(f"水菜萌: 抱歉，出错了... {e}")
        
        print("-" * 40)
    
    print("\n" + "=" * 60)
    print("测试完成！")
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(test_minamo())
