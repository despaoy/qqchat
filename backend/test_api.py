#!/usr/bin/env python3
"""
测试后端API功能
"""
import httpx
import asyncio
import json

BACKEND_URL = "http://127.0.0.1:8080"

async def test_backend():
    print(f"测试后端 API: {BACKEND_URL}")
    print("=" * 60)
    
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            # 测试 1: 健康检查
            print("\n[1/6] 健康检查...")
            try:
                r = await client.get(f"{BACKEND_URL}/health")
                print(f"  状态码: {r.status_code}")
                if r.status_code == 200:
                    data = r.json()
                    print(f"  服务状态: {data.get('status')}")
                    print(f"  Ollama: {data.get('ollama', {}).get('available')}")
            except Exception as e:
                print(f"  错误: {e}")
            
            # 测试 2: 获取统计数据
            print("\n[2/6] 获取统计数据...")
            try:
                r = await client.get(f"{BACKEND_URL}/api/stats")
                print(f"  状态码: {r.status_code}")
                if r.status_code == 200:
                    data = r.json()
                    print(f"  今日回复数: {data.get('todayReplies')}")
                    print(f"  平均响应时间: {data.get('avgResponseTime')}s")
                    print(f"  活跃会话: {data.get('activeSessions')}")
            except Exception as e:
                print(f"  错误: {e}")
            
            # 测试 3: 获取LoRA模型
            print("\n[3/6] 获取LoRA模型...")
            try:
                r = await client.get(f"{BACKEND_URL}/api/loras?status=active")
                print(f"  状态码: {r.status_code}")
                if r.status_code == 200:
                    data = r.json()
                    loras = data.get('loras', [])
                    print(f"  找到 {len(loras)} 个激活的LoRA模型")
                    for lora in loras:
                        print(f"    - {lora.get('name')}: {lora.get('description')}")
            except Exception as e:
                print(f"  错误: {e}")
            
            # 测试 4: 生成回复 - 测试消息1
            print("\n[4/6] 测试生成回复 (消息1)...")
            test_message_1 = "你好，我想了解一下这个项目"
            try:
                r = await client.post(
                    f"{BACKEND_URL}/api/generate",
                    json={
                        "message": test_message_1,
                        "sessionType": "private",
                        "sessionId": "test_123",
                        "userId": "user_001",
                        "userName": "测试用户"
                    }
                )
                print(f"  状态码: {r.status_code}")
                if r.status_code == 200:
                    data = r.json()
                    print(f"  输入: {test_message_1}")
                    print(f"  回复: {data.get('reply', '')[:100]}...")
                    print(f"  模型: {data.get('model')}")
                    print(f"  耗时: {data.get('costTime')}s")
            except Exception as e:
                print(f"  错误: {e}")
            
            # 测试 5: 生成回复 - 测试消息2
            print("\n[5/6] 测试生成回复 (消息2)...")
            test_message_2 = "今天天气怎么样？"
            try:
                r = await client.post(
                    f"{BACKEND_URL}/api/generate",
                    json={
                        "message": test_message_2,
                        "sessionType": "private",
                        "sessionId": "test_123",
                        "userId": "user_001",
                        "userName": "测试用户"
                    }
                )
                print(f"  状态码: {r.status_code}")
                if r.status_code == 200:
                    data = r.json()
                    print(f"  输入: {test_message_2}")
                    print(f"  回复: {data.get('reply', '')[:100]}...")
                    print(f"  模型: {data.get('model')}")
                    print(f"  耗时: {data.get('costTime')}s")
            except Exception as e:
                print(f"  错误: {e}")
            
            # 测试 6: 获取消息历史
            print("\n[6/6] 获取消息历史...")
            try:
                r = await client.get(f"{BACKEND_URL}/api/messages?limit=10")
                print(f"  状态码: {r.status_code}")
                if r.status_code == 200:
                    data = r.json()
                    messages = data.get('messages', [])
                    print(f"  找到 {len(messages)} 条历史消息")
                    for i, msg in enumerate(messages[:3]):
                        print(f"    [{i+1}] {msg.get('userName')}: {msg.get('message', '')[:30]}...")
            except Exception as e:
                print(f"  错误: {e}")
    
    except Exception as e:
        print(f"\n连接失败: {e}")
        print("\n请确保后端服务正在运行 (http://127.0.0.1:8080)")
    
    print("\n" + "=" * 60)
    print("测试完成！")

if __name__ == "__main__":
    asyncio.run(test_backend())
