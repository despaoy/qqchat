#!/usr/bin/env python3
"""
测试 NapCat API 连接（使用正确的 Token）
"""
import httpx
import asyncio

NAPCAT_URL = "http://127.0.0.1:6099"
TOKEN = "2e8dc4b58b38"

async def test_napcat():
    print(f"测试 NapCat 连接: {NAPCAT_URL}")
    print(f"使用 Token: {TOKEN}")
    print("=" * 50)
    
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            # 测试 1: 获取登录信息
            print("\n[1/2] 测试获取登录信息...")
            try:
                r = await client.get(
                    f"{NAPCAT_URL}/get_login_info",
                    params={"token": TOKEN}
                )
                print(f"  状态码: {r.status_code}")
                print(f"  响应: {r.text[:200]}")
            except Exception as e:
                print(f"  错误: {e}")
            
            # 测试 2: 测试 API 根路径
            print("\n[2/2] 测试 API 根路径...")
            try:
                r = await client.get(NAPCAT_URL)
                print(f"  状态码: {r.status_code}")
                print(f"  响应: {r.text[:200]}")
            except Exception as e:
                print(f"  错误: {e}")
    
    except Exception as e:
        print(f"\n连接失败: {e}")

if __name__ == "__main__":
    asyncio.run(test_napcat())
