#!/usr/bin/env python3
"""
QQ智能助手 - NoneBot2 机器人
连接 NapCat，实现自动回复功能
"""
import os
import sys
import asyncio
import logging
from datetime import datetime
from typing import Optional, Dict, Any

import httpx
import nonebot
from nonebot import on_message, on_command
from nonebot.adapters.onebot.v11 import (
    Bot,
    Event,
    Message,
    MessageEvent,
    GroupMessageEvent,
    PrivateMessageEvent,
    MessageSegment
)
from nonebot.exception import FinishedException
from nonebot.log import logger, default_format
from nonebot.plugin import PluginMetadata

# 配置日志
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
logger.remove()
logger.add(sys.stdout, level=logging.INFO, format=default_format)

# 加载环境变量
try:
    from dotenv import load_dotenv
    # 先尝试加载 .env.bot，如果不存在则加载 .env
    env_bot_path = os.path.join(os.path.dirname(__file__), '.env.bot')
    if os.path.exists(env_bot_path):
        load_dotenv(env_bot_path)
    else:
        load_dotenv()
except ImportError:
    pass

# ============================================
# 配置
# ============================================
NAPCAT_URL = os.getenv("NAPCAT_URL", "http://127.0.0.1:6099")
BACKEND_API_URL = os.getenv("BACKEND_API_URL", "http://127.0.0.1:8080")
BOT_NAME = os.getenv("BOT_NAME", "QQ智能助手")

# ============================================
# 初始化 NoneBot
# ============================================
__plugin_meta__ = PluginMetadata(
    name="QQ智能助手",
    description="基于本地大语言模型的QQ智能助手",
    usage="直接@机器人或发送消息即可",
)

# 配置 NoneBot
nonebot.init(port=int(os.getenv("PORT", "8081")))

# ============================================
# 消息处理 - 群聊消息
# ============================================
async def is_at_me(bot: Bot, event: MessageEvent) -> bool:
    """检查是否是群聊@我的消息"""
    logger.info(f"检查消息 - bot.self_id: {bot.self_id}, event: {type(event)}")
    if isinstance(event, GroupMessageEvent):
        logger.info(f"群消息 - message: {event.message}")
        
        # 方法1：检查消息段中的at
        for seg in event.message:
            logger.info(f"消息段 - type: {seg.type}, data: {seg.data}")
            if seg.type == "at" and str(seg.data.get("qq", "")) == str(bot.self_id):
                logger.info("匹配到@我的消息（消息段方式）！")
                return True
        
        # 方法2：检查文本中是否包含 @qq号
        message_str = str(event.message)
        logger.info(f"消息字符串: {message_str}")
        if f"[at:qq={bot.self_id}]" in message_str:
            logger.info("匹配到@我的消息（文本方式）！")
            return True
        
        # 方法3：检查文本中是否包含 @昵称
        message_text = event.message.extract_plain_text()
        logger.info(f"消息文本: {message_text}")
        if message_text.startswith("@"):
            logger.info("匹配到@消息（文本以@开头）！")
            return True
    
    return False

async def is_private_message(bot: Bot, event: MessageEvent) -> bool:
    """检查是否是私聊消息"""
    return isinstance(event, PrivateMessageEvent)

# 匹配群聊@消息（优先级更高）
group_at_message = on_message(rule=is_at_me, priority=10, block=True)

# 匹配私聊消息
private_message = on_message(rule=is_private_message, priority=20, block=True)

# 通用消息捕获（用于调试）
all_messages = on_message(priority=100, block=False)

@all_messages.handle()
async def handle_all_messages(bot: Bot, event: MessageEvent):
    """捕获所有消息用于调试"""
    logger.info(f"收到消息 - 类型: {type(event).__name__}, 内容: {event.message}")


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


@group_at_message.handle()
async def handle_group_at_message(bot: Bot, event: GroupMessageEvent):
    """处理群聊@消息"""
    try:
        # 获取消息内容（移除@部分）
        message_text = event.message.extract_plain_text().strip()
        
        if not message_text:
            await group_at_message.finish(f"您好！我是{BOT_NAME}，有什么可以帮您的吗？")
            return
        
        # 记录日志
        logger.info(f"收到群聊消息 - 群ID: {event.group_id}, "
                   f"用户: {event.sender.nickname}({event.sender.user_id}), "
                   f"消息: {message_text[:50]}...")
        
        # 调用后端生成回复
        reply_text = await call_backend_generate(
            message=message_text,
            session_type="group",
            session_id=str(event.group_id),
            user_id=str(event.sender.user_id),
            user_name=event.sender.nickname or "未知用户"
        )
        
        # 发送回复
        await group_at_message.finish(Message(reply_text))
        
    except FinishedException:
        raise
    except Exception as e:
        logger.error(f"处理群聊消息出错: {e}")
        await group_at_message.finish("抱歉，处理您的消息时出错了，请稍后再试。")


@private_message.handle()
async def handle_private_message(bot: Bot, event: PrivateMessageEvent):
    """处理私聊消息"""
    try:
        message_text = event.message.extract_plain_text().strip()
        
        if not message_text:
            await private_message.finish(f"您好！我是{BOT_NAME}，有什么可以帮您的吗？")
            return
        
        # 记录日志
        logger.info(f"收到私聊消息 - 用户: {event.sender.nickname}({event.sender.user_id}), "
                   f"消息: {message_text[:50]}...")
        
        # 调用后端生成回复
        reply_text = await call_backend_generate(
            message=message_text,
            session_type="private",
            session_id=str(event.sender.user_id),
            user_id=str(event.sender.user_id),
            user_name=event.sender.nickname or "未知用户"
        )
        
        # 发送回复
        await private_message.finish(Message(reply_text))
        
    except FinishedException:
        raise
    except Exception as e:
        logger.error(f"处理私聊消息出错: {e}")
        await private_message.finish("抱歉，处理您的消息时出错了，请稍后再试。")


# ============================================
# 启动机器人
# ============================================
def run_bot():
    """启动机器人"""
    # 配置驱动器（使用反向 WebSocket 连接 NapCat）
    driver = nonebot.get_driver()
    
    # 注册 OneBot 适配器
    from nonebot.adapters.onebot.v11 import Adapter as OneBotV11Adapter
    driver.register_adapter(OneBotV11Adapter)
    
    # 打印启动信息
    logger.info("=" * 50)
    logger.info("QQ智能助手 - NoneBot2 机器人")
    logger.info(f"NapCat 地址: {NAPCAT_URL}")
    logger.info(f"后端 API 地址: {BACKEND_API_URL}")
    logger.info("=" * 50)
    
    # 启动 NoneBot
    nonebot.run()


if __name__ == "__main__":
    run_bot()
