#!/usr/bin/env python3
"""
QQ智能助手 - 简化版机器人
使用 NapCat HTTP API 实现自动回复
"""
import os
import sys
import time
import logging
from datetime import datetime
from typing import Optional, Dict, Any

import httpx
from dotenv import load_dotenv

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# 加载环境变量
load_dotenv()

# ============================================
# 配置
# ============================================
NAPCAT_URL = os.getenv("NAPCAT_URL", "http://127.0.0.1:6099")
BACKEND_API_URL = os.getenv("BACKEND_API_URL", "http://127.0.0.1:8080")
BOT_NAME = os.getenv("BOT_NAME", "QQ智能助手")
POLL_INTERVAL = float(os.getenv("POLL_INTERVAL", "2.0"))

# 记录已处理的消息ID
processed_message_ids = set()


async def call_backend_generate(message: str, session_type: str, 
                              session_id: str, user_id: str, user_name: str) -> Optional[str]:
    """调用后端 API 生成回复"""
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                f"{BACKEND_API_URL}/api/generate",
                json={
                    "message": message,
                    "sessionType": session_type,
                    "sessionId": session_id,
                    "userId": user_id,
                    "userName": user_name
                }
            )
            if response.status_code == 200:
                data = response.json()
                return data.get("reply", "抱歉，我无法生成回复")
    except Exception as e:
        logger.error(f"调用后端 API 失败: {e}")
    
    return "抱歉，后端服务暂时不可用，请稍后再试"


async def send_message(napcat_url: str, message_type: str, target_id: str, message: str):
    """通过 NapCat 发送消息"""
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            if message_type == "group":
                # 发送群消息
                response = await client.post(
                    f"{napcat_url}/send_group_msg",
                    json={
                        "group_id": int(target_id),
                        "message": message
                    }
                )
            elif message_type == "private":
                # 发送私聊消息
                response = await client.post(
                    f"{napcat_url}/send_private_msg",
                    json={
                        "user_id": int(target_id),
                        "message": message
                    }
                )
            else:
                logger.error(f"未知的消息类型: {message_type}")
                return False
            
            if response.status_code == 200:
                logger.info(f"消息发送成功: {message_type} - {target_id}")
                return True
            else:
                logger.error(f"消息发送失败: {response.status_code} - {response.text}")
                return False
                
    except Exception as e:
        logger.error(f"发送消息出错: {e}")
        return False


async def get_group_messages(napcat_url: str, group_id: int, count: int = 20):
    """获取群消息"""
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.get(
                f"{napcat_url}/get_group_msg_history",
                params={
                    "group_id": group_id,
                    "count": count
                }
            )
            if response.status_code == 200:
                return response.json()
    except Exception as e:
        logger.error(f"获取群消息失败: {e}")
    return None


async def process_message(napcat_url: str, msg: Dict[str, Any]):
    """处理单条消息"""
    message_id = msg.get("message_id")
    if message_id in processed_message_ids:
        return
    
    # 标记为已处理
    processed_message_ids.add(message_id)
    if len(processed_message_ids) > 1000:
        processed_message_ids.clear()
    
    message_type = msg.get("message_type")
    raw_message = msg.get("raw_message", "")
    sender = msg.get("sender", {})
    user_id = str(sender.get("user_id", ""))
    user_name = sender.get("nickname", "未知用户")
    
    # 检查是否是自己的消息
    # 这里需要根据实际情况调整
    
    logger.info(f"收到消息 - 类型: {message_type}, 用户: {user_name}({user_id}), 内容: {raw_message[:50]}")
    
    # 处理群消息
    if message_type == "group":
        group_id = str(msg.get("group_id", ""))
        
        # 检查是否@了机器人
        # 简单检查：消息中是否包含 @
        if "@" in raw_message:
            logger.info(f"检测到@消息 - 群: {group_id}")
            
            # 生成回复
            reply_text = await call_backend_generate(
                message=raw_message.replace("@", "").strip(),
                session_type="group",
                session_id=group_id,
                user_id=user_id,
                user_name=user_name
            )
            
            # 发送回复
            await send_message(napcat_url, "group", group_id, reply_text)
    
    # 处理私聊消息
    elif message_type == "private":
        logger.info(f"检测到私聊消息 - 用户: {user_id}")
        
        # 生成回复
        reply_text = await call_backend_generate(
            message=raw_message,
            session_type="private",
            session_id=user_id,
            user_id=user_id,
            user_name=user_name
        )
        
        # 发送回复
        await send_message(napcat_url, "private", user_id, reply_text)


async def main():
    """主函数"""
    logger.info("=" * 50)
    logger.info("QQ智能助手 - 简化版机器人")
    logger.info(f"NapCat 地址: {NAPCAT_URL}")
    logger.info(f"后端 API 地址: {BACKEND_API_URL}")
    logger.info("=" * 50)
    
    # 测试 NapCat 连接
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            response = await client.get(f"{NAPCAT_URL}/get_login_info")
            if response.status_code == 200:
                login_info = response.json()
                logger.info(f"NapCat 连接成功！登录账号: {login_info.get('data', {}).get('nickname', '未知')}")
            else:
                logger.error(f"NapCat 连接失败: {response.status_code}")
                return
    except Exception as e:
        logger.error(f"无法连接到 NapCat: {e}")
        logger.error("请确保 NapCat 正在运行，并且 HTTP 服务已开启（端口 6099）")
        return
    
    logger.info("机器人启动完成！开始监听消息...")
    logger.info(f"轮询间隔: {POLL_INTERVAL} 秒")
    
    # 注意：简化版本使用轮询方式，实际生产建议使用 WebSocket
    # 这里只是一个演示版本
    
    logger.info("")
    logger.info="提示：这是一个简化版本，使用轮询方式检查消息。"
    logger.info="建议：在生产环境中使用 WebSocket 连接。"
    logger.info("")
    
    # 简单的演示：定期打印状态
    while True:
        try:
            # 这里可以添加实际的消息轮询逻辑
            # 为了演示，我们只打印状态
            await asyncio.sleep(POLL_INTERVAL)
            
        except KeyboardInterrupt:
            logger.info("收到中断信号，正在退出...")
            break
        except Exception as e:
            logger.error(f"主循环出错: {e}")
            await asyncio.sleep(POLL_INTERVAL)


if __name__ == "__main__":
    asyncio.run(main())
