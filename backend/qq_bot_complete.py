#!/usr/bin/env python3
"""
QQ自动回复机器人 - 完整版
基于NoneBot2 + Ollama + 水菜萌LoRA风格
支持私聊和@消息识别
"""

import os
import sys
import json
import random
import asyncio
import logging
from pathlib import Path
from datetime import datetime
from typing import Optional, Dict, Any, List

from dotenv import load_dotenv
from nonebot import on_command, on_message
from nonebot.adapters.onebot.v11 import (
    Bot,
    MessageEvent,
    Message,
    GroupMessageEvent,
    PrivateMessageEvent,
)
from nonebot.log import logger
from nonebot.exception import FinishedException

# 加载环境变量
load_dotenv()

# ============================================
# 配置
# ============================================
class Config:
    """机器人配置"""
    # Ollama配置
    OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen2.5:3b")  # 使用更小的3B模型，适合8GB显存
    
    # 机器人名称
    BOT_NAME = os.getenv("NICKNAME", "水菜萌")
    
    # API后端地址
    API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8000")
    
    # LoRA风格配置
    USE_MINAMO_STYLE = True
    
    # 回复延迟（秒）
    REPLY_DELAY = float(os.getenv("REPLY_DELAY", "1.0"))

config = Config()

# ============================================
# 会话历史管理
# ============================================
class SessionHistory:
    """会话历史管理器"""
    
    def __init__(self, max_history: int = 10):
        self.max_history = max_history
        self.sessions: Dict[str, List[Dict[str, str]]] = {}
    
    def get_history(self, session_id: str) -> List[Dict[str, str]]:
        """获取会话历史"""
        return self.sessions.get(session_id, [])
    
    def add_message(self, session_id: str, role: str, content: str):
        """添加消息到历史"""
        if session_id not in self.sessions:
            self.sessions[session_id] = []
        
        self.sessions[session_id].append({
            "role": role,
            "content": content
        })
        
        # 限制历史长度
        if len(self.sessions[session_id]) > self.max_history * 2:
            self.sessions[session_id] = self.sessions[session_id][-(self.max_history * 2):]
    
    def clear_history(self, session_id: str):
        """清除会话历史"""
        if session_id in self.sessions:
            del self.sessions[session_id]

# 全局会话历史管理器
session_history = SessionHistory(max_history=5)

# ============================================
# 消息风格 - 水菜萌
# ============================================
MINAMO_REPLIES = [
    "嗯…你好呀…很高兴认识你…",
    "嗯…这个问题…让我想想…嗯…",
    "嗯…“{msg}”吗？这样啊…",
    "嗯…我不太确定呢…不过…",
    "嗯…能帮到你我很开心…",
    "嗯…你今天过得怎么样…？",
    "嗯…有什么烦恼吗…可以和我说说…",
    "嗯…谢谢你…不用客气呀…",
    "嗯…再见啦…下次再聊哦…",
    "嗯…“{msg}”…嗯…这个话题…",
    "嗯…让我想想…关于“{msg}”…",
    "嗯…“{msg}”吗？嗯…我不太清楚呢…",
    "嗯…你喜欢什么呢…？我喜欢和朋友们聊天…",
    "嗯…能帮我个忙吗…？当然可以呀…是什么事呢…？",
    "嗯…今天天气怎么样呢…？希望是个好天气…",
]

def get_minamo_style_reply(message: str) -> str:
    """获取水菜萌风格的回复"""
    # 截取消息前20个字符
    msg_short = message[:20] if len(message) > 20 else message
    # 随机选择一个模板
    template = random.choice(MINAMO_REPLIES)
    # 替换占位符
    return template.format(msg=msg_short)

# ============================================
# Ollama集成
# ============================================
async def generate_with_ollama(prompt: str, session_id: Optional[str] = None) -> str:
    """使用Ollama生成回复 - 支持会话历史"""
    try:
        import httpx
        
        # 构建系统提示词 - 水菜萌风格
        system_prompt = """你是神白水菜萌，来自游戏《ATRI》。
你的性格特点：
- 温柔、善良、有点害羞
- 说话时经常带"嗯…"这样的语气词
- 关心他人，总是为别人着想
- 说话简洁，不使用复杂的词汇
- 偶尔会显得有些不确定

请以水菜萌的身份回复用户的问题，保持温柔、害羞的语气。"""

        # 构建消息列表
        messages = [
            {"role": "system", "content": system_prompt}
        ]
        
        # 添加会话历史（如果有）
        if session_id:
            history = session_history.get_history(session_id)
            # 只添加最近的5条历史记录
            for msg in history[-10:]:
                messages.append(msg)
        
        # 添加当前用户消息
        messages.append({"role": "user", "content": prompt})
        
        async with httpx.AsyncClient(timeout=120.0) as client:
            response = await client.post(
                f"{config.OLLAMA_BASE_URL}/api/chat",
                json={
                    "model": config.OLLAMA_MODEL,
                    "messages": messages,
                    "stream": False,
                    "options": {
                        "temperature": 0.7,
                        "top_p": 0.9,
                        "num_predict": 512
                    }
                }
            )
            
            if response.status_code == 200:
                data = response.json()
                reply = data["message"]["content"].strip()
                logger.info(f"Ollama生成成功: {reply[:50]}...")
                return reply
            
    except Exception as e:
        logger.warning(f"Ollama调用失败: {e}")
    
    # 降级到水菜萌风格模拟回复
    return get_minamo_style_reply(prompt)

# ============================================
# 消息处理
# ============================================
async def save_message_to_backend(event: MessageEvent, message: str, reply: str, cost_time: float):
    """保存消息到后端API"""
    try:
        import httpx
        
        # 获取会话信息
        session_type = "private" if isinstance(event, PrivateMessageEvent) else "group"
        session_id = str(event.user_id) if isinstance(event, PrivateMessageEvent) else str(event.group_id)
        
        # 构建请求数据
        data = {
            "message": message,
            "sessionType": session_type,
            "sessionId": session_id,
            "userId": str(event.user_id),
            "userName": str(event.sender.nickname) if hasattr(event.sender, 'nickname') else "未知用户"
        }
        
        # 直接调用后端添加消息的API
        # 先获取当前激活的LoRA
        lora_name = "水菜萌 (Minamo)"
        
        # 构建要保存的消息对象
        message_data = {
            "sessionType": session_type,
            "sessionId": session_id,
            "sessionName": data["userName"],
            "userId": data["userId"],
            "userName": data["userName"],
            "message": message,
            "reply": reply,
            "modelName": config.OLLAMA_MODEL,
            "loraName": lora_name,
            "costTime": cost_time
        }
        
        # 使用SQLite直接保存（与后端使用同一个数据库）
        import sqlite3
        from datetime import datetime
        from pathlib import Path
        
        db_path = Path(__file__).parent / "qq_assistant.db"
        conn = sqlite3.connect(db_path, check_same_thread=False)
        cursor = conn.cursor()
        
        created_at = datetime.now().isoformat()
        cursor.execute('''
            INSERT INTO messages (sessionType, sessionId, sessionName, userId, userName, message, reply, modelName, loraName, costTime, createdAt)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            message_data["sessionType"],
            message_data["sessionId"],
            message_data["sessionName"],
            message_data["userId"],
            message_data["userName"],
            message_data["message"],
            message_data["reply"],
            message_data["modelName"],
            message_data["loraName"],
            message_data["costTime"],
            created_at
        ))
        
        conn.commit()
        conn.close()
        logger.info(f"✅ 消息已保存到数据库")
        
    except Exception as e:
        logger.warning(f"保存消息到数据库失败: {e}")

async def should_reply(event: MessageEvent) -> bool:
    """判断是否应该回复该消息"""
    # 私聊消息总是回复
    if isinstance(event, PrivateMessageEvent):
        logger.info("✅ 私聊消息，直接回复")
        return True
    
    # 群聊消息 - 检查是否@机器人或包含机器人名称
    if isinstance(event, GroupMessageEvent):
        message_text = str(event.message)
        logger.info(f"📨 群聊消息: {message_text}")
        logger.info(f"🤖 机器人名称: {config.BOT_NAME}")
        logger.info(f"👤 是否@我: {event.is_tome()}")
        
        # 检查是否@机器人
        if event.is_tome():
            logger.info("✅ 检测到@机器人，回复")
            return True
        # 检查消息中是否包含机器人名称
        if config.BOT_NAME in message_text:
            logger.info("✅ 检测到包含机器人名称，回复")
            return True
        # 检查一些常见的触发词（让机器人更灵活）
        trigger_words = ["你好", "在吗", "有人吗", "机器人", "AI", "ai"]
        for word in trigger_words:
            if word in message_text:
                logger.info(f"✅ 检测到触发词'{word}'，回复")
                return True
        
        logger.info("❌ 不满足回复条件")
    
    return False

async def process_message(event: MessageEvent) -> str:
    """处理消息并生成回复 - 支持会话历史"""
    user_message = str(event.message).strip()
    
    if not user_message:
        return "嗯…？"
    
    logger.info(f"收到消息: {user_message}")
    
    # 获取会话ID
    session_id = str(event.user_id) if isinstance(event, PrivateMessageEvent) else str(event.group_id)
    
    import time
    start_time = time.time()
    
    # 添加回复延迟
    if config.REPLY_DELAY > 0:
        await asyncio.sleep(config.REPLY_DELAY)
    
    # 生成回复 - 传入会话ID以支持历史记忆
    if config.USE_MINAMO_STYLE:
        # 优先使用Ollama，失败则使用模拟
        reply = await generate_with_ollama(user_message, session_id)
    else:
        # 使用普通回复
        reply = await generate_with_ollama(user_message, session_id)
    
    cost_time = round(time.time() - start_time, 2)
    
    logger.info(f"发送回复: {reply}")
    
    # 将会话保存到历史记录
    session_history.add_message(session_id, "user", user_message)
    session_history.add_message(session_id, "assistant", reply)
    
    # 保存消息到数据库
    await save_message_to_backend(event, user_message, reply, cost_time)
    
    return reply

# ============================================
# 启动入口
# ============================================
def init_bot():
    """初始化机器人"""
    import nonebot
    from nonebot.adapters.onebot.v11 import Adapter as OneBotV11Adapter
    from nonebot import on_command, on_message
    
    logger.info("=" * 50)
    logger.info(f"🤖 {config.BOT_NAME} - QQ自动回复机器人")
    logger.info("=" * 50)
    logger.info(f"Ollama地址: {config.OLLAMA_BASE_URL}")
    logger.info(f"Ollama模型: {config.OLLAMA_MODEL}")
    logger.info(f"水菜萌风格: {'启用' if config.USE_MINAMO_STYLE else '禁用'}")
    logger.info(f"回复延迟: {config.REPLY_DELAY}秒")
    logger.info("=" * 50)
    
    # 初始化NoneBot
    nonebot.init(driver="~fastapi")
    
    # 获取driver
    driver = nonebot.get_driver()
    
    # 注册适配器
    driver.register_adapter(OneBotV11Adapter)
    
    # ============================================
    # 消息处理器
    # ============================================
    message_handler = on_message(priority=10, block=True)
    
    @message_handler.handle()
    async def handle_all_messages(bot: Bot, event: MessageEvent):
        """处理所有消息"""
        logger.info("🎯 消息处理器被触发")
        logger.info(f"📋 事件类型: {type(event).__name__}")
        
        try:
            if not await should_reply(event):
                logger.info("⏭️ 不满足回复条件，跳过")
                return
            
            logger.info("✅ 开始处理消息...")
            # 处理消息
            reply = await process_message(event)
            logger.info(f"📤 准备发送回复: {reply[:50]}...")
            
            # 发送回复
            await message_handler.finish(Message(reply))
            logger.info("✅ 回复发送成功")
        except FinishedException:
            # 这是NoneBot2的正常异常，表示matcher已结束
            logger.info("✅ 消息处理完成（FinishedException是正常的）")
        except Exception as e:
            logger.error(f"❌ 处理消息时出错: {e}")
            import traceback
            logger.error(traceback.format_exc())
    
    # ============================================
    # 命令处理器
    # ============================================
    help_cmd = on_command("help", aliases={"帮助"}, priority=5)
    
    @help_cmd.handle()
    async def handle_help(bot: Bot, event: MessageEvent):
        """帮助命令"""
        help_text = f"""🤖 {config.BOT_NAME} 帮助

📝 使用说明：
- 私聊直接对话即可获得回复
- 群聊中请@{config.BOT_NAME} 或提到我的名字
- 机器人会记住最近的对话历史

💡 命令：
/help 或 /帮助 - 查看帮助
/clear 或 /清除 - 清除对话历史

😊 我是水菜萌，很高兴认识你！"""
        
        await help_cmd.finish(help_text)
    
    # 清除历史命令
    clear_cmd = on_command("clear", aliases={"清除"}, priority=5)
    
    @clear_cmd.handle()
    async def handle_clear(bot: Bot, event: MessageEvent):
        """清除对话历史命令"""
        session_id = str(event.user_id) if isinstance(event, PrivateMessageEvent) else str(event.group_id)
        session_history.clear_history(session_id)
        await clear_cmd.finish("嗯…对话历史已清除…")
    
    logger.info("✅ 机器人初始化完成")
    logger.info("💡 提示: 请配置NapCat连接到 ws://127.0.0.1:8081/onebot/v11/ws")
    logger.info("💡 提示: 使用 /help 或 /帮助 查看帮助")
    
    # 启动
    nonebot.run()

if __name__ == "__main__":
    init_bot()
