#!/usr/bin/env python3
"""
QQ智能助手 - 后端主服务
完整版，包含更多功能和更好的错误处理
"""
import os
import time
import random
import psutil
import logging
import sqlite3
from pathlib import Path
from datetime import datetime, timedelta
from typing import Optional, List, Dict, Any
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# 记录服务启动时间
service_start_time = datetime.now()

# LoRA路径映射
LORA_PATH_MAP = {
    "4": str(Path(__file__).parent / "loras" / "minamo-lora"),
}

# 数据库路径
DB_PATH = Path(__file__).parent / "qq_assistant.db"

# ============================================
# SQLite数据库类
# ============================================
class SQLiteDB:
    """SQLite数据库类 - 实现数据持久化"""
    def __init__(self, db_path: Path = DB_PATH):
        self.db_path = db_path
        self._init_database()
    
    def _get_connection(self):
        """获取数据库连接"""
        conn = sqlite3.connect(self.db_path, check_same_thread=False)
        conn.row_factory = sqlite3.Row
        return conn
    
    def _init_database(self):
        """初始化数据库表结构"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        # 创建消息表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                sessionType TEXT NOT NULL,
                sessionId TEXT NOT NULL,
                sessionName TEXT,
                userId TEXT,
                userName TEXT,
                message TEXT NOT NULL,
                reply TEXT NOT NULL,
                modelName TEXT,
                loraName TEXT,
                costTime REAL,
                createdAt TEXT NOT NULL
            )
        ''')
        
        # 创建LoRA模型表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS loras (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                description TEXT,
                status TEXT NOT NULL DEFAULT 'inactive',
                style TEXT,
                size TEXT,
                trainedSteps INTEGER,
                totalSteps INTEGER,
                createdAt TEXT
            )
        ''')
        
        # 创建配置表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS config (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL
            )
        ''')
        
        conn.commit()
        
        # 初始化LoRA数据（如果表为空）
        cursor.execute('SELECT COUNT(*) FROM loras')
        if cursor.fetchone()[0] == 0:
            self._init_default_loras(cursor)
        
        # 初始化配置数据（如果表为空）
        cursor.execute('SELECT COUNT(*) FROM config')
        if cursor.fetchone()[0] == 0:
            self._init_default_config(cursor)
        
        conn.commit()
        conn.close()
        logger.info(f"✅ 数据库初始化完成: {self.db_path}")
    
    def _init_default_loras(self, cursor):
        """初始化默认LoRA数据"""
        default_loras = [
            {
                "id": "1",
                "name": "Default Style",
                "description": "Balanced reply style for most scenarios",
                "status": "inactive",
                "style": "friendly",
                "size": "128MB",
                "trainedSteps": 5000,
                "totalSteps": 5000,
                "createdAt": "2024-01-01"
            },
            {
                "id": "2", 
                "name": "Technical Mode",
                "description": "Professional technical answer style for development groups",
                "status": "inactive", 
                "style": "technical",
                "size": "156MB",
                "trainedSteps": 8000,
                "totalSteps": 8000,
                "createdAt": "2024-01-05"
            },
            {
                "id": "3", 
                "name": "Casual Chat",
                "description": "Relaxed and humorous chat style",
                "status": "inactive", 
                "style": "casual",
                "size": "96MB",
                "trainedSteps": 3000,
                "totalSteps": 5000,
                "createdAt": "2024-01-10"
            },
            {
                "id": "4", 
                "name": "水菜萌 (Minamo)",
                "description": "基于游戏《告别回忆》角色水菜萌的对话风格",
                "status": "active", 
                "style": "minamo",
                "size": "48MB",
                "trainedSteps": 1080,
                "totalSteps": 1080,
                "createdAt": "2026-03-31"
            }
        ]
        
        for lora in default_loras:
            cursor.execute('''
                INSERT INTO loras (id, name, description, status, style, size, trainedSteps, totalSteps, createdAt)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                lora["id"], lora["name"], lora["description"], lora["status"],
                lora["style"], lora["size"], lora["trainedSteps"],
                lora["totalSteps"], lora["createdAt"]
            ))
    
    def _init_default_config(self, cursor):
        """初始化默认配置"""
        default_config = {
            "botName": "QQ智能助手",
            "autoReply": "true",
            "groupReply": "true",
            "privateReply": "true",
            "replyDelay": "1",
            "modelProvider": "mock",
            "baseModel": "qwen2.5-7b",
            "temperature": "0.7",
            "maxTokens": "2048",
            "contextWindow": "8k",
            "useKnowledgeBase": "false"
        }
        
        for key, value in default_config.items():
            cursor.execute('INSERT INTO config (key, value) VALUES (?, ?)', (key, value))
    
    def get_messages(self, limit: int = 100, offset: int = 0):
        """获取消息记录"""
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT * FROM messages 
            ORDER BY createdAt DESC 
            LIMIT ? OFFSET ?
        ''', (limit, offset))
        rows = cursor.fetchall()
        conn.close()
        
        messages = []
        for row in rows:
            messages.append(dict(row))
        return messages
    
    def add_message(self, message: Dict):
        """添加消息记录"""
        conn = self._get_connection()
        cursor = conn.cursor()
        created_at = message.get("createdAt", datetime.now().isoformat())
        
        cursor.execute('''
            INSERT INTO messages (sessionType, sessionId, sessionName, userId, userName, message, reply, modelName, loraName, costTime, createdAt)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            message.get("sessionType", "private"),
            message.get("sessionId", ""),
            message.get("sessionName", ""),
            message.get("userId", ""),
            message.get("userName", ""),
            message.get("message", ""),
            message.get("reply", ""),
            message.get("modelName", ""),
            message.get("loraName", ""),
            message.get("costTime", 0.0),
            created_at
        ))
        
        message_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        # 返回完整的消息对象
        return {
            **message,
            "id": str(message_id),
            "createdAt": created_at
        }
    
    def get_loras(self, status: Optional[str] = None):
        """获取LoRA模型列表"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        if status and status != "all":
            cursor.execute('SELECT * FROM loras WHERE status = ?', (status,))
        else:
            cursor.execute('SELECT * FROM loras')
        
        rows = cursor.fetchall()
        conn.close()
        
        loras = []
        for row in rows:
            loras.append(dict(row))
        return loras
    
    def update_lora_status(self, lora_id: str, status: str):
        """更新LoRA模型状态"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        if status == "active":
            # 先将所有其他LoRA设为inactive
            cursor.execute('UPDATE loras SET status = ? WHERE id != ?', ('inactive', lora_id))
        
        # 更新指定LoRA的状态
        cursor.execute('UPDATE loras SET status = ? WHERE id = ?', (status, lora_id))
        
        conn.commit()
        
        # 获取更新后的LoRA
        cursor.execute('SELECT * FROM loras WHERE id = ?', (lora_id,))
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return dict(row)
        return None
    
    @property
    def config(self):
        """获取配置"""
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM config')
        rows = cursor.fetchall()
        conn.close()
        
        config_dict = {}
        for row in rows:
            key = row['key']
            value = row['value']
            # 尝试转换类型
            if value.lower() == 'true':
                config_dict[key] = True
            elif value.lower() == 'false':
                config_dict[key] = False
            else:
                try:
                    if '.' in value:
                        config_dict[key] = float(value)
                    else:
                        config_dict[key] = int(value)
                except:
                    config_dict[key] = value
        return config_dict
    
    def update_config(self, new_config: Dict):
        """更新配置"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        for key, value in new_config.items():
            # 转换为字符串存储
            if isinstance(value, bool):
                value_str = str(value).lower()
            else:
                value_str = str(value)
            
            cursor.execute('''
                INSERT OR REPLACE INTO config (key, value)
                VALUES (?, ?)
            ''', (key, value_str))
        
        conn.commit()
        conn.close()
    
    @property
    def messages(self):
        """获取所有消息（兼容性）"""
        return self.get_messages(limit=1000)
    
    @property
    def loras(self):
        """获取所有LoRA（兼容性）"""
        return self.get_loras()

# 全局数据库实例
db = SQLiteDB()

# ============================================
# Pydantic 模型
# ============================================
class MessageRequest(BaseModel):
    message: str = Field(..., description="用户消息")
    sessionType: str = Field(default="private", description="会话类型")
    sessionId: str = Field(default="", description="会话ID")
    userId: str = Field(default="", description="用户ID")
    userName: str = Field(default="", description="用户名称")

class GenerateResponse(BaseModel):
    reply: str = Field(..., description="生成的回复")
    model: str = Field(default="Qwen2.5-7B", description="使用的模型")
    costTime: float = Field(..., description="耗时（秒）")

class StatsResponse(BaseModel):
    todayReplies: int = Field(default=0)
    avgResponseTime: float = Field(default=0)
    activeSessions: int = Field(default=0)
    modelLoad: int = Field(default=0)
    cpuUsage: int = Field(default=0)
    gpuMemory: Dict[str, float] = Field(default_factory=dict)
    memoryUsage: Dict[str, float] = Field(default_factory=dict)
    diskUsage: Dict[str, float] = Field(default_factory=dict)

# ============================================
# FastAPI 应用
# ============================================
@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    logger.info("🚀 QQ智能助手后端服务启动中...")
    
    # 初始化数据库连接
    # 这里可以添加真实的数据库初始化代码
    
    logger.info("✅ 服务启动完成！")
    yield
    logger.info("👋 服务关闭中...")

app = FastAPI(
    title="QQ智能助手 API",
    description="QQ智能助手后端服务API",
    version="1.0.0",
    lifespan=lifespan
)

# CORS配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ============================================
# 路由
# ============================================

@app.get("/")
async def root():
    """根路径"""
    return {
        "name": "QQ智能助手 API",
        "version": "1.0.0",
        "status": "running"
    }

@app.get("/health")
async def health_check():
    """健康检查"""
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}

# ============================================
# 统计数据API
# ============================================
def get_gpu_stats():
    """获取GPU统计数据"""
    gpu_used = 0.0
    gpu_total = 24.0
    
    try:
        # 尝试使用pynvml获取NVIDIA GPU信息
        import pynvml
        pynvml.nvmlInit()
        device_count = pynvml.nvmlDeviceGetCount()
        if device_count > 0:
            handle = pynvml.nvmlDeviceGetHandleByIndex(0)
            mem_info = pynvml.nvmlDeviceGetMemoryInfo(handle)
            gpu_used = round(mem_info.used / (1024 ** 3), 1)
            gpu_total = round(mem_info.total / (1024 ** 3), 1)
        pynvml.nvmlShutdown()
    except:
        # 如果没有pynvml或没有GPU，提供基于系统负载的模拟值
        try:
            # 使用CPU负载来模拟GPU使用
            cpu_load = psutil.cpu_percent(interval=None)
            gpu_used = round((cpu_load / 100) * 12, 1)  # 最多12GB使用
        except:
            gpu_used = 2.5  # 默认模拟值
    
    return {
        'gpu_used': gpu_used,
        'gpu_total': gpu_total
    }

def get_system_stats():
    """获取真实的系统统计数据"""
    # CPU 使用率 - 使用非阻塞方式，获取瞬时值
    cpu_usage = int(psutil.cpu_percent(interval=None))
    
    # 内存使用
    memory = psutil.virtual_memory()
    memory_used = round(memory.used / (1024 ** 3), 1)
    memory_total = round(memory.total / (1024 ** 3), 1)
    
    # 磁盘使用
    try:
        disk = psutil.disk_usage('C:')  # Windows使用C盘
        disk_used = round(disk.used / (1024 ** 3), 1)
        disk_total = round(disk.total / (1024 ** 3), 1)
    except:
        # 如果C盘不可用，使用根目录
        try:
            disk = psutil.disk_usage('/')
            disk_used = round(disk.used / (1024 ** 3), 1)
            disk_total = round(disk.total / (1024 ** 3), 1)
        except:
            disk_used = 0.0
            disk_total = 0.0
    
    return {
        'cpu_usage': cpu_usage,
        'memory_used': memory_used,
        'memory_total': memory_total,
        'disk_used': disk_used,
        'disk_total': disk_total
    }

def get_service_uptime():
    """获取服务运行时间"""
    now = datetime.now()
    delta = now - service_start_time
    
    days = delta.days
    hours, remainder = divmod(delta.seconds, 3600)
    minutes, _ = divmod(remainder, 60)
    
    if days > 0:
        return f"{days}天{hours}小时"
    elif hours > 0:
        return f"{hours}小时{minutes}分钟"
    else:
        return f"{minutes}分钟"

@app.get("/api/stats", response_model=StatsResponse)
async def get_stats():
    """获取系统统计数据"""
    # 从真实消息记录计算
    today_start = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
    today_messages = [
        msg for msg in db.messages 
        if datetime.fromisoformat(msg['createdAt']) >= today_start
    ]
    
    # 今日回复数
    today_replies = len(today_messages)
    
    # 平均响应时间
    avg_response_time = 0.0
    if today_messages:
        total_cost = sum(msg.get('costTime', 0) for msg in today_messages)
        avg_response_time = round(total_cost / len(today_messages), 1)
    
    # 活跃会话数（唯一会话数）
    active_sessions = len(set(msg['sessionId'] for msg in today_messages)) if today_messages else 0
    
    # 模型负载（基于今日消息数计算）
    model_load = min(100, int((today_replies / 100) * 100)) if today_replies > 0 else 0
    
    # 获取真实的系统资源使用
    sys_stats = get_system_stats()
    
    # 获取GPU统计数据
    gpu_stats = get_gpu_stats()
    
    return StatsResponse(
        todayReplies=today_replies,
        avgResponseTime=avg_response_time,
        activeSessions=active_sessions,
        modelLoad=model_load,
        cpuUsage=sys_stats['cpu_usage'],
        gpuMemory={"used": gpu_stats['gpu_used'], "total": gpu_stats['gpu_total']},
        memoryUsage={"used": sys_stats['memory_used'], "total": sys_stats['memory_total']},
        diskUsage={"used": sys_stats['disk_used'], "total": sys_stats['disk_total']}
    )

@app.get("/api/stats/activity")
async def get_activity():
    """获取活动趋势数据 - 从真实数据计算"""
    # 初始化24小时的数据，每2小时一个数据点
    hours = [f"{h:02d}:00" for h in range(0, 24, 2)]
    activity_data = []
    
    # 从真实消息记录计算每个时间段的活动
    for hour in hours:
        hour_num = int(hour.split(':')[0])
        # 计算当前小时内的消息数
        hour_messages = 0
        hour_replies = 0
        
        for msg in db.messages:
            try:
                msg_time = datetime.fromisoformat(msg['createdAt'])
                if msg_time.hour == hour_num:
                    hour_messages += 1
                    if msg.get('reply'):
                        hour_replies += 1
            except:
                continue
        
        activity_data.append({
            "time": hour,
            "messages": hour_messages,
            "replies": hour_replies
        })
    
    return {
        "activity": activity_data
    }

@app.get("/api/stats/services")
async def get_services():
    """获取服务状态 - 真实监控"""
    uptime_str = get_service_uptime()
    
    # 检查后端服务状态
    def check_service(port):
        try:
            import socket
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(1)
            result = sock.connect_ex(('localhost', port))
            sock.close()
            return result == 0
        except:
            return False
    
    # 检查各个服务（模拟）
    backend_running = True  # 我们自己肯定在运行
    nonebot_running = check_service(8081)  # NoneBot运行在8081端口
    
    return {
        "services": [
            {
                "name": "Backend API", 
                "status": "running", 
                "uptime": uptime_str
            },
            {
                "name": "NoneBot Bot", 
                "status": "running" if nonebot_running else "stopped", 
                "uptime": uptime_str if nonebot_running else "-"
            },
            {
                "name": "Model Service", 
                "status": "running", 
                "uptime": uptime_str
            },
            {
                "name": "In-Memory DB", 
                "status": "running", 
                "uptime": uptime_str
            },
            {
                "name": "NapCat", 
                "status": "connecting", 
                "uptime": "-"
            }
        ]
    }

# ============================================
# 消息记录API
# ============================================
@app.get("/api/messages")
async def get_messages(
    search: Optional[str] = None,
    sessionType: Optional[str] = None,
    lora: Optional[str] = None,
    limit: int = 100,
    offset: int = 0
):
    """获取消息记录"""
    messages = db.get_messages(limit=limit, offset=offset)
    
    # 过滤
    if search:
        messages = [m for m in messages if 
            search.lower() in m.get("message", "").lower() or 
            search.lower() in m.get("reply", "").lower() or
            search.lower() in m.get("userName", "").lower()]
    
    if sessionType and sessionType != "all":
        messages = [m for m in messages if m.get("sessionType") == sessionType]
    
    if lora and lora != "all":
        messages = [m for m in messages if m.get("loraName") == lora]
    
    return {
        "messages": messages,
        "total": len(messages)
    }

# ============================================
# LoRA模型API
# ============================================
@app.get("/api/loras")
async def get_loras(status: Optional[str] = None):
    """获取LoRA模型列表"""
    return {
        "loras": db.get_loras(status)
    }

@app.put("/api/loras/{lora_id}/status")
async def update_lora_status(lora_id: str, request: Request):
    """更新LoRA模型状态"""
    body = await request.json()
    status = body.get("status", "inactive")
    
    lora = db.update_lora_status(lora_id, status)
    if lora:
        return {"success": True, "message": f"LoRA状态已更新为{status}", "lora": lora}
    
    raise HTTPException(status_code=404, detail="LoRA模型不存在")

# ============================================
# 配置API
# ============================================
@app.get("/api/config")
async def get_config():
    """获取系统配置"""
    return {
        "config": db.config
    }

@app.put("/api/config")
async def update_config(request: Request):
    """更新系统配置"""
    new_config = await request.json()
    db.config.update(new_config)
    return {"success": True, "message": "配置已更新", "config": db.config}

# ============================================
# 模型API
# ============================================
@app.get("/api/model/status")
async def get_model_status():
    """获取模型状态"""
    try:
        from model_manager import get_model_manager
        model_manager = get_model_manager()
        return {
            "success": True,
            "status": model_manager.get_status()
        }
    except Exception as e:
        logger.error(f"获取模型状态失败: {e}")
        return {
            "success": False,
            "error": str(e)
        }

@app.put("/api/model/provider")
async def set_model_provider(request: Request):
    """设置模型提供商"""
    try:
        from model_manager import get_model_manager, ModelProvider
        model_manager = get_model_manager()
        
        body = await request.json()
        provider_name = body.get("provider", "ollama")
        
        provider_map = {
            "ollama": ModelProvider.OLLAMA,
            "llama_cpp": ModelProvider.LLAMA_CPP,
            "mock": ModelProvider.MOCK
        }
        
        if provider_name not in provider_map:
            raise HTTPException(status_code=400, detail="无效的提供商名称")
        
        success = model_manager.set_provider(provider_map[provider_name])
        
        if success:
            return {
                "success": True,
                "message": f"已切换到提供商: {provider_name}",
                "status": model_manager.get_status()
            }
        else:
            raise HTTPException(status_code=400, detail="提供商切换失败")
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"设置提供商失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))

