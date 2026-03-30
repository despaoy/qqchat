#!/usr/bin/env python3
"""
测试 NapCat API 连接（使用 Header Token）
"""
import httpx
import asyncio

NAPCAT_URL = "http://127.0.0.1:6099"
TOKEN = "2e8dc4b58b38"

async def test_napcat():
    print(f"测试 NapCat 连接: {NAPCAT_URL}")
    print(f"使用 Token: {TOKEN}")
    print("=" * 50)
    
    headers = {
        "Authorization": f"Bearer {TOKEN}",
        "Content-Type": "application/json"
    }
    
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            # 测试 1: 获取登录信息（使用 Header）
            print("\n[1/3] 测试获取登录信息（Header Token）...")
            try:
                r = await client.get(
                    f"{NAPCAT_URL}/get_login_info",
                    headers=headers
                )
                print(f"  状态码: {r.status_code}")
                if r.status_code == 200:
                    data = r.json()
                    print(f"  登录信息: {data}")
            except Exception as e:
                print(f"  错误: {e}")
            
            # 测试 2: 获取登录信息（使用 URL 参数）
            print("\n[2/3] 测试获取登录信息（URL Token）...")
            try:
                r = await client.get(
                    f"{NAPCAT_URL}/get_login_info",
                    params={"token": TOKEN}
                )
                print(f"  状态码: {r.status_code}")
                if r.status_code == 200:
                    data = r.json()
                    print(f"  登录信息: {data}")
            except Exception as e:
                print(f"  错误: {e}")
            
            # 测试 3: 获取好友列表
            print("\n[3/3] 测试获取好友列表...")
            try:
                r = await client.get(
                    f"{NAPCAT_URL}/get_friend_list",
                    params={"token": TOKEN}
                )
                print(f"  状态码: {r.status_code}")
                if r.status_code == 200:
                    data = r.json()
                    print(f"  好友数量: {len(data.get('data', []))}")
            except Exception as e:
                print(f"  错误: {e}")
    
    except Exception as e:
        print(f"\n连接失败: {e}")

if __name__ == "__main__":
    asyncio.run(test_napcat())
