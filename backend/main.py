#!/usr/bin/env python3
"""
QQ智能助手 - 后端主服务
完整版，包含更多功能和更好的错误处理
"""
import os
import time
import random
import logging
from datetime import datetime, timedelta
from typing import Optional, List, Dict, Any
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from dotenv import load_dotenv

# Ollama 集成
try:
    import ollama
    OLLAMA_AVAILABLE = True
except ImportError:
    OLLAMA_AVAILABLE = False
    ollama = None

# 搜索功能集成
try:
    from ddgs import DDGS
    SEARCH_AVAILABLE = True
except ImportError:
    SEARCH_AVAILABLE = False
    DDGS = None

# 加载环境变量
load_dotenv()

# Ollama 配置
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen2.5:3b-instruct-q4_K_M")
OLLAMA_TIMEOUT = int(os.getenv("OLLAMA_TIMEOUT", "60"))

# 配置 Ollama 客户端
if OLLAMA_AVAILABLE:
    ollama_client = ollama.Client(host=OLLAMA_URL)
else:
    ollama_client = None

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# ============================================
# 数据存储类（内存存储，演示用）
# ============================================
class InMemoryDB:
    """内存数据库类（生产环境请替换为真实数据库）"""
    def __init__(self):
        self.messages: List[Dict] = []
        self.loras: List[Dict] = [
            {
                "id": "1",
                "name": "默认风格",
                "description": "平衡的回复风格，适合大多数场景",
                "status": "active",
                "style": "friendly",
                "size": "128MB",
                "trainedSteps": 5000,
                "totalSteps": 5000,
                "createdAt": "2024-01-01"
            },
            {
                "id": "2", 
                "name": "技术模式",
                "description": "专业的技术解答风格，适合开发群",
                "status": "inactive", 
                "style": "technical",
                "size": "156MB",
                "trainedSteps": 8000,
                "totalSteps": 8000,
                "createdAt": "2024-01-05"
            },
            {
                "id": "3", 
                "name": "闲聊模式",
                "description": "轻松幽默的聊天风格",
                "status": "inactive", 
                "style": "casual",
                "size": "96MB",
                "trainedSteps": 3000,
                "totalSteps": 5000,
                "createdAt": "2024-01-10"
            }
        ]
        self.config: Dict = {
            "botName": "QQ智能助手",
            "language": "zh-CN",
            "timezone": "Asia/Shanghai",
            "autoReply": True,
            "groupReply": True,
            "privateReply": True,
            "replyDelay": 1,
            "defaultReplyTemplate": "",
            "modelProvider": "mock",
            "baseModel": "qwen2.5-7b",
            "temperature": 0.7,
            "maxTokens": 2048,
            "contextWindow": "8k",
            "useKnowledgeBase": False,
            "errorAlerts": True,
            "dailyStats": True,
            "anomalyDetection": False,
            "sensitiveWordFilter": True,
            "contentModeration": True,
            "adminQQs": ""
        }
        self.knowledge_documents: List[Dict] = []
        self.knowledge_categories: List[Dict] = [
            {
                "id": "1",
                "name": "技术文档",
                "description": "包含技术栈说明、API文档等",
                "documentCount": 0,
                "icon": "FileSpreadsheet"
            },
            {
                "id": "2",
                "name": "常见问题",
                "description": "用户常见问题解答整理",
                "documentCount": 0,
                "icon": "FolderOpen"
            },
            {
                "id": "3",
                "name": "产品说明",
                "description": "产品功能介绍和使用指南",
                "documentCount": 0,
                "icon": "FileText"
            }
        ]
        self._init_sample_messages()
    
    def clear_all_messages(self):
        """清除所有历史消息"""
        self.messages = []
        logger.info("所有历史消息已清除")
    
    def _init_sample_messages(self):
        """初始化示例消息 - 当前为空，用于测试"""
        self.messages = []
    
    def get_messages(self, limit: int = 100, offset: int = 0):
        return self.messages[offset:offset+limit]
    
    def add_message(self, message: Dict):
        message["id"] = str(len(self.messages) + 1)
        message["createdAt"] = datetime.now().isoformat()
        self.messages.insert(0, message)
        return message
    
    def get_loras(self, status: Optional[str] = None):
        if status and status != "all":
            return [l for l in self.loras if l["status"] == status]
        return self.loras
    
    def update_lora_status(self, lora_id: str, status: str):
        for lora in self.loras:
            if lora["id"] == lora_id:
                lora["status"] = status
                if status == "active":
                    for other in self.loras:
                        if other["id"] != lora_id:
                            other["status"] = "inactive"
                return lora
        return None
    
    def get_knowledge_stats(self):
        """获取知识库统计数据"""
        total_documents = len(self.knowledge_documents)
        total_vectors = sum(doc.get("vectorCount", 0) for doc in self.knowledge_documents)
        total_retrievals = sum(doc.get("retrievalCount", 0) for doc in self.knowledge_documents)
        
        # 今日检索数（模拟）
        today = datetime.now().date()
        today_retrievals = 0
        
        # 更新分类统计
        for category in self.knowledge_categories:
            category["documentCount"] = len([
            doc for doc in self.knowledge_documents 
            if doc.get("category") == category["name"]
            ])
        
        return {
            "totalDocuments": total_documents,
            "totalVectors": total_vectors,
            "totalRetrievals": total_retrievals,
            "todayRetrievals": today_retrievals,
            "categories": self.knowledge_categories
        }
    
    def get_knowledge_documents(self, category: Optional[str] = None, search: Optional[str] = None, 
                                 limit: int = 100, offset: int = 0):
        """获取知识库文档列表"""
        docs = self.knowledge_documents
        
        if category and category != "all":
            docs = [doc for doc in docs if doc.get("category") == category]
        
        if search:
            search_lower = search.lower()
            docs = [doc for doc in docs if 
                search_lower in doc.get("title", "").lower() or 
                search_lower in doc.get("description", "").lower()]
        
        return docs[offset:offset+limit], len(docs)
    
    def add_knowledge_document(self, document: Dict):
        """添加知识库文档"""
        document["id"] = str(len(self.knowledge_documents) + 1)
        document["createdAt"] = datetime.now().isoformat()
        document["updatedAt"] = datetime.now().isoformat()
        document["vectorCount"] = document.get("vectorCount", 0)
        document["retrievalCount"] = document.get("retrievalCount", 0)
        self.knowledge_documents.insert(0, document)
        
        # 更新分类统计
        for category in self.knowledge_categories:
            if category["name"] == document.get("category"):
                category["documentCount"] += 1
                break
        
        return document
    
    def delete_knowledge_document(self, doc_id: str):
        """删除知识库文档"""
        for i, doc in enumerate(self.knowledge_documents):
            if doc["id"] == doc_id:
                # 更新分类统计
                category_name = doc.get("category")
                for category in self.knowledge_categories:
                    if category["name"] == category_name:
                        category["documentCount"] = max(0, category["documentCount"] - 1)
                        break
                
                self.knowledge_documents.pop(i)
                return True
        return False

# 全局数据库实例
db = InMemoryDB()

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
    ollama_status = "unavailable"
    if OLLAMA_AVAILABLE and ollama_client is not None:
        try:
            ollama_client.list()
            ollama_status = "available"
        except Exception:
            ollama_status = "connected_but_error"
    
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "ollama": {
            "available": OLLAMA_AVAILABLE,
            "status": ollama_status,
            "model": OLLAMA_MODEL,
            "url": OLLAMA_URL
        }
    }

# ============================================
# 统计数据API
# ============================================
@app.get("/api/stats", response_model=StatsResponse)
async def get_stats():
    """获取系统统计数据 - 基于真实消息记录"""
    today = datetime.now().date()
    
    # 计算今日的消息统计
    today_messages = []
    total_response_time = 0.0
    active_session_ids = set()
    
    for msg in db.messages:
        try:
            msg_date = datetime.fromisoformat(msg["createdAt"]).date()
            if msg_date == today:
                today_messages.append(msg)
                total_response_time += msg.get("costTime", 0)
                if msg.get("sessionId"):
                    active_session_ids.add(msg["sessionId"])
        except (ValueError, KeyError):
            continue
    
    # 计算统计值
    today_replies = len(today_messages)
    avg_response_time = 0.0
    if today_replies > 0:
        avg_response_time = round(total_response_time / today_replies, 1)
    
    active_sessions = len(active_session_ids)
    
    # 使用有意义的默认值，如果没有数据
    if today_replies == 0:
        today_replies = 0
        avg_response_time = 0.0
        active_sessions = 0
    
    return StatsResponse(
        todayReplies=today_replies,
        avgResponseTime=avg_response_time,
        activeSessions=active_sessions,
        modelLoad=random.randint(40, 70),  # 保留随机值，需要真实GPU数据
        cpuUsage=random.randint(30, 60),
        gpuMemory={"used": 8.6, "total": 16.0},
        memoryUsage={"used": 8.2, "total": 16.0},
        diskUsage={"used": 320, "total": 500}
    )

@app.get("/api/stats/activity")
async def get_activity():
    """获取活动趋势数据 - 基于真实消息记录"""
    # 按小时统计今日的活动
    today = datetime.now().date()
    hourly_stats = {f"{h:02d}:00": {"messages": 0, "replies": 0} for h in [0, 4, 8, 12, 16, 20, 23]}
    
    for msg in db.messages:
        try:
            msg_time = datetime.fromisoformat(msg["createdAt"])
            if msg_time.date() == today:
                hour = msg_time.hour
                # 找到最近的时间点
                target_hour = 0
                if hour < 4:
                    target_hour = 0
                elif hour < 8:
                    target_hour = 4
                elif hour < 12:
                    target_hour = 8
                elif hour < 16:
                    target_hour = 12
                elif hour < 20:
                    target_hour = 16
                elif hour < 23:
                    target_hour = 20
                else:
                    target_hour = 23
                
                time_key = f"{target_hour:02d}:00"
                hourly_stats[time_key]["messages"] += 1
                hourly_stats[time_key]["replies"] += 1
        except (ValueError, KeyError):
            continue
    
    # 构建响应
    activity_data = []
    for time_point in ["00:00", "04:00", "08:00", "12:00", "16:00", "20:00", "23:00"]:
        activity_data.append({
            "time": time_point,
            "messages": hourly_stats[time_point]["messages"],
            "replies": hourly_stats[time_point]["replies"]
        })
    
    return {
        "activity": activity_data
    }

@app.get("/api/stats/services")
async def get_services():
    """获取服务状态"""
    return {
        "services": [
            {"name": "NoneBot 机器人", "status": "running", "uptime": "3天12小时"},
            {"name": "模型服务", "status": "running", "uptime": "3天12小时"},
            {"name": "Redis 缓存", "status": "running", "uptime": "5天8小时"},
            {"name": "MySQL 数据库", "status": "running", "uptime": "5天8小时"},
            {"name": "NapCat", "status": "connecting", "uptime": "-"}
        ]
    }

@app.get("/api/stats/network")
async def get_network_status():
    """获取网络状态"""
    import random
    today_replies = len([
        msg for msg in db.messages 
        if datetime.fromisoformat(msg["createdAt"]).date() == datetime.now().date()
    ])
    
    return {
        "websocketConnected": True,
        "latency": random.randint(15, 50),
        "todayMessages": today_replies,
        "apiSuccessRate": 99.8,
        "avgResponseTime": 0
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

@app.post("/api/messages/clear")
async def clear_all_messages():
    """清除所有历史消息"""
    db.clear_all_messages()
    return {"success": True, "message": "所有历史消息已清除"}

# ============================================
# 知识库API
# ============================================
@app.get("/api/knowledge/stats")
async def get_knowledge_stats():
    """获取知识库统计数据"""
    return db.get_knowledge_stats()

@app.get("/api/knowledge/documents")
async def get_knowledge_documents(
    category: Optional[str] = None,
    search: Optional[str] = None,
    limit: int = 100,
    offset: int = 0
):
    """获取知识库文档列表"""
    documents, total = db.get_knowledge_documents(category, search, limit, offset)
    return {
        "documents": documents,
        "total": total
    }

@app.post("/api/knowledge/documents")
async def upload_knowledge_document(request: Request):
    """上传文档到知识库"""
    form = await request.form()
    file = form.get("file")
    
    if not file:
        raise HTTPException(status_code=400, detail="请选择要上传的文件")
    
    # 计算文件大小
    content = await file.read()
    file_size = len(content)
    
    # 模拟向量化（实际项目中需要真实的向量化处理）
    vector_count = max(1, file_size // 100)
    
    document = {
        "title": file.filename,
        "description": f"上传的文档: {file.filename}",
        "category": "技术文档",
        "type": "document",
        "fileName": file.filename,
        "fileSize": f"{(file_size / 1024):.2f} KB",
        "vectorCount": vector_count,
        "retrievalCount": 0
    }
    
    new_doc = db.add_knowledge_document(document)
    return {
        "success": True,
        "message": "文档上传成功",
        "document": new_doc
    }

@app.post("/api/knowledge/documents/link")
async def add_knowledge_link(request: Request):
    """添加链接到知识库"""
    body = await request.json()
    url = body.get("url")
    title = body.get("title")
    description = body.get("description")
    category = body.get("category", "技术文档")
    
    if not url or not title:
        raise HTTPException(status_code=400, detail="请提供URL和标题")
    
    document = {
        "title": title,
        "description": description or f"链接: {url}",
        "category": category,
        "type": "link",
        "url": url,
        "vectorCount": 10,
        "retrievalCount": 0
    }
    
    new_doc = db.add_knowledge_document(document)
    return {
        "success": True,
        "message": "链接添加成功",
        "document": new_doc
    }

@app.post("/api/knowledge/documents/text")
async def add_knowledge_text(request: Request):
    """添加文本到知识库"""
    body = await request.json()
    title = body.get("title")
    content = body.get("content")
    description = body.get("description")
    category = body.get("category", "技术文档")
    
    if not title or not content:
        raise HTTPException(status_code=400, detail="请提供标题和内容")
    
    # 计算向量化条目
    vector_count = max(1, len(content) // 200)
    
    document = {
        "title": title,
        "description": description or f"文本: {title}",
        "category": category,
        "type": "text",
        "content": content,
        "vectorCount": vector_count,
        "retrievalCount": 0
    }
    
    new_doc = db.add_knowledge_document(document)
    return {
        "success": True,
        "message": "文本添加成功",
        "document": new_doc
    }

@app.delete("/api/knowledge/documents/{doc_id}")
async def delete_knowledge_document(doc_id: str):
    """删除知识库文档"""
    success = db.delete_knowledge_document(doc_id)
    if success:
        return {"success": True, "message": "文档删除成功"}
    raise HTTPException(status_code=404, detail="文档不存在")

# ============================================
# 搜索功能
# ============================================
def search_web(query: str, max_results: int = 5) -> List[Dict[str, str]]:
    """使用 DuckDuckGo 搜索网页"""
    if not SEARCH_AVAILABLE:
        logger.warning("搜索功能不可用")
        return []
    
    try:
        logger.info(f"正在搜索: {query}")
        with DDGS() as ddgs:
            results = []
            for r in ddgs.text(query, max_results=max_results):
                results.append({
                    "title": r.get("title", ""),
                    "url": r.get("url", ""),
                    "snippet": r.get("body", "")
                })
            logger.info(f"搜索完成，找到 {len(results)} 条结果")
            return results
    except Exception as e:
        logger.error(f"搜索失败: {e}")
        return []

def should_search(message: str) -> bool:
    """判断是否需要搜索"""
    # 简单的启发式规则：包含以下关键词时触发搜索
    search_keywords = [
        "今天", "昨天", "明天", "最新", "现在", "当前",
        "天气", "新闻", "股价", "价格", "汇率",
        "怎么", "如何", "什么是", "介绍一下",
        "搜索", "查一下", "帮我找"
    ]
    message_lower = message.lower()
    for keyword in search_keywords:
        if keyword in message_lower:
            return True
    return False

def build_prompt_with_search(message: str, search_results: List[Dict[str, str]]) -> str:
    """构建包含搜索结果的提示词"""
    if not search_results:
        return message
    
    prompt = f"用户问题：{message}\n\n"
    prompt += "以下是搜索到的相关信息，请根据这些信息回答用户问题：\n\n"
    
    for i, result in enumerate(search_results, 1):
        prompt += f"[{i}] {result['title']}\n"
        prompt += f"链接：{result['url']}\n"
        prompt += f"摘要：{result['snippet']}\n\n"
    
    prompt += "请根据以上搜索结果，用简洁、准确的语言回答用户问题。如果搜索结果中有相关链接，可以在回答中提及。"
    return prompt

# ============================================
# 测试API - 生成回复
# ============================================
async def generate_with_ollama(message: str, use_search: bool = False) -> tuple[str, str]:
    """使用 Ollama 生成回复，支持搜索增强"""
    if not OLLAMA_AVAILABLE or ollama_client is None:
        raise RuntimeError("Ollama 客户端不可用")
    
    try:
        # 判断是否需要搜索
        search_results = []
        if use_search or should_search(message):
            search_results = search_web(message)
        
        # 构建提示词
        if search_results:
            prompt = build_prompt_with_search(message, search_results)
            logger.info(f"使用搜索增强，找到 {len(search_results)} 条结果")
        else:
            prompt = message
        
        logger.info(f"调用 Ollama 模型: {OLLAMA_MODEL}")
        response = ollama_client.generate(
            model=OLLAMA_MODEL,
            prompt=prompt,
            options={
                "temperature": 0.7,
                "top_p": 0.9,
                "max_tokens": 1024
            }
        )
        reply = response.get("response", "").strip()
        return reply, OLLAMA_MODEL
    except Exception as e:
        logger.error(f"Ollama 调用失败: {e}")
        raise

def generate_mock_reply(message: str, lora_name: str) -> str:
    """生成模拟回复（Ollama 不可用时使用）"""
    replies = {
        "默认风格": [
            f"好的，我来帮您处理这个问题！您说的是：{message[:30]}...",
            f"这个问题很有趣，让我想想... 关于：{message[:30]}",
            f"当然可以！以下是我的建议：{message[:30]}",
            f"感谢您的提问！这是我的回答：{message[:30]}",
        ],
        "技术模式": [
            f"技术问题收到！让我从技术角度分析：{message[:30]}...",
            f"这是一个很好的技术问题。关于{message[:20]}，我的分析如下：",
            f"从技术层面来看，{message[:30]}... 让我详细解释一下。",
        ],
        "闲聊模式": [
            f"哈哈，这个问题有意思！{message[:30]}... 让我陪你聊聊～",
            f"哇，好问题！{message[:30]}，我来说说我的想法～",
            f"嘿嘿，你说的是：{message[:30]}... 这个我知道！",
        ]
    }
    style_replies = replies.get(lora_name, replies["默认风格"])
    return random.choice(style_replies)

@app.post("/api/generate")
async def generate_reply(request: MessageRequest):
    """生成回复（使用 Ollama 或模拟回复）"""
    start_time = time.time()
    
    # 获取当前激活的LoRA
    active_lora = next((l for l in db.loras if l["status"] == "active"), None)
    lora_name = active_lora["name"] if active_lora else "默认风格"
    
    reply = ""
    model_name = "Mock-Model"
    
    # 尝试使用 Ollama
    use_ollama = False
    if OLLAMA_AVAILABLE and ollama_client is not None:
        try:
            reply, model_name = await generate_with_ollama(request.message)
            use_ollama = True
            logger.info(f"使用 Ollama 生成回复成功")
        except Exception as e:
            logger.warning(f"Ollama 不可用，使用模拟回复: {e}")
    
    # 如果 Ollama 不可用，使用模拟回复
    if not use_ollama:
        reply = generate_mock_reply(request.message, lora_name)
        model_name = "Mock-Model"
    
    cost_time = round(time.time() - start_time, 2)
    
    # 保存消息记录
    db.add_message({
        "sessionType": request.sessionType,
        "sessionId": request.sessionId,
        "sessionName": request.userName or "测试会话",
        "userId": request.userId,
        "userName": request.userName,
        "message": request.message,
        "reply": reply,
        "modelName": model_name,
        "loraName": lora_name,
        "costTime": cost_time
    })
    
    return GenerateResponse(
        reply=reply,
        model=model_name,
        costTime=cost_time
    )

# ============================================
# 错误处理
# ============================================
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """全局异常处理"""
    logger.error(f"请求异常: {exc}")
    return JSONResponse(
        status_code=500,
        content={
            "success": False,
            "error": str(exc),
            "message": "服务器内部错误"
        }
    )

# ============================================
# 启动入口
# ============================================
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8080,
        reload=True
    )
