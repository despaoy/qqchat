#!/usr/bin/env python3
"""
测试 NapCat API 连接
"""
import httpx
import asyncio

NAPCAT_URL = "http://127.0.0.1:6099"

async def test_napcat():
    print(f"测试 NapCat 连接: {NAPCAT_URL}")
    print("=" * 50)
    
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            # 测试 1: 访问根路径
            print("\n[1/3] 测试根路径...")
            try:
                r = await client.get(NAPCAT_URL)
                print(f"  状态码: {r.status_code}")
                print(f"  响应: {r.text[:100]}")
            except Exception as e:
                print(f"  错误: {e}")
            
            # 测试 2: 获取登录信息
            print("\n[2/3] 测试获取登录信息...")
            try:
                r = await client.get(f"{NAPCAT_URL}/get_login_info")
                print(f"  状态码: {r.status_code}")
                if r.status_code == 200:
                    data = r.json()
                    print(f"  登录信息: {data}")
            except Exception as e:
                print(f"  错误: {e}")
            
            # 测试 3: 获取好友列表
            print("\n[3/3] 测试获取好友列表...")
            try:
                r = await client.get(f"{NAPCAT_URL}/get_friend_list")
                print(f"  状态码: {r.status_code}")
                if r.status_code == 200:
                    data = r.json()
                    print(f"  好友数量: {len(data.get('data', []))}")
            except Exception as e:
                print(f"  错误: {e}")
    
    except Exception as e:
        print(f"\n连接失败: {e}")
        print("\n请确保:")
        print("  1. NapCat 正在运行")
        print("  2. HTTP 服务已开启（端口 6099）")
        print("  3. 防火墙允许本地连接")

if __name__ == "__main__":
    asyncio.run(test_napcat())
