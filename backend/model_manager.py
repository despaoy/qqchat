#!/usr/bin/env python3
"""
统一模型管理器 - 支持 Ollama 和 llama.cpp 双后端
"""

import os
import sys
import logging
from pathlib import Path
from typing import Optional, List, Dict, Any, Tuple
from abc import ABC, abstractmethod
from enum import Enum

logger = logging.getLogger(__name__)

class ModelProvider(Enum):
    """模型提供商枚举"""
    OLLAMA = "ollama"
    LLAMA_CPP = "llama_cpp"
    TRANSFORMERS_PEFT = "transformers_peft"
    MOCK = "mock"

class BaseModelProvider(ABC):
    """基础模型提供商接口"""
    
    @abstractmethod
    def is_available(self) -> bool:
        """检查提供商是否可用"""
        pass
    
    @abstractmethod
    def is_model_ready(self) -> bool:
        """检查模型是否就绪"""
        pass
    
    @abstractmethod
    def ensure_ready(self) -> bool:
        """确保模型就绪"""
        pass
    
    @abstractmethod
    def generate(
        self,
        prompt: str,
        session_history: Optional[List[Dict[str, str]]] = None,
        rag_docs: Optional[List[str]] = None
    ) -> Tuple[str, float]:
        """生成回复"""
        pass
    
    @abstractmethod
    def get_status(self) -> Dict[str, Any]:
        """获取状态"""
        pass
    
    @abstractmethod
    def set_temperature(self, temperature: float):
        """设置温度"""
        pass
    
    @abstractmethod
    def set_max_tokens(self, max_tokens: int):
        """设置最大token数"""
        pass

class MockModelProvider(BaseModelProvider):
    """模拟模型提供商 - 用于开发测试"""
    
    def __init__(self):
        self.temperature = 0.7
        self.max_tokens = 2048
        logger.info("MockModelProvider 初始化")
    
    def is_available(self) -> bool:
        return True
    
    def is_model_ready(self) -> bool:
        return True
    
    def ensure_ready(self) -> bool:
        return True
    
    def generate(
        self,
        prompt: str,
        session_history: Optional[List[Dict[str, str]]] = None,
        rag_docs: Optional[List[str]] = None
    ) -> Tuple[str, float]:
        import time
        import random
        start_time = time.time()
        
        replies = [
            f"感谢您的提问！这是我的回答：{prompt[:50]}...",
            f"好问题！让我想想...关于「{prompt[:30]}」，我认为...",
            f"收到！这是一个很好的问题。{prompt[:40]}是一个有趣的话题。",
            f"您好！我来帮您解答这个问题：{prompt[:40]}",
        ]
        
        reply = random.choice(replies)
        
        if rag_docs and len(rag_docs) > 0:
            reply += "\n\n（根据知识库检索结果生成）"
        
        cost_time = time.time() - start_time + random.uniform(1.0, 2.0)
        return reply, cost_time
    
    def get_status(self) -> Dict[str, Any]:
        return {
            "ready": True,
            "provider": "mock",
            "modelName": "MockModel",
            "temperature": self.temperature,
            "maxTokens": self.max_tokens
        }
    
    def set_temperature(self, temperature: float):
        self.temperature = max(0.0, min(2.0, temperature))
    
    def set_max_tokens(self, max_tokens: int):
        self.max_tokens = max(64, min(4096, max_tokens))

class OllamaModelProvider(BaseModelProvider):
    """Ollama 模型提供商"""
    
    def __init__(
        self,
        model_name: str = "qwen2.5:7b",
        base_url: str = "http://localhost:11434"
    ):
        self.model_name = model_name
        self.base_url = base_url
        self.temperature = 0.7
        self.top_p = 0.9
        self.max_tokens = 2048
        logger.info(f"OllamaModelProvider 初始化: {model_name}")
    
    def is_available(self) -> bool:
        """检查 Ollama 服务是否运行"""
        try:
            import httpx
            response = httpx.get(f"{self.base_url}/api/tags", timeout=5)
            return response.status_code == 200
        except Exception as e:
            logger.debug(f"Ollama 服务不可用: {e}")
            return False
    
    def is_model_ready(self) -> bool:
        """检查模型是否已下载"""
        try:
            import httpx
            response = httpx.get(f"{self.base_url}/api/tags", timeout=10)
            if response.status_code == 200:
                data = response.json()
                models = [m["name"] for m in data.get("models", [])]
                return self.model_name in models
            return False
        except Exception as e:
            logger.error(f"检查模型失败: {e}")
            return False
    
    def ensure_ready(self) -> bool:
        """确保模型就绪"""
        if not self.is_available():
            logger.error("❌ Ollama 服务未运行！")
            logger.error("请先启动 Ollama: https://ollama.com/")
            return False
        
        if not self.is_model_ready():
            logger.info(f"模型 {self.model_name} 未找到，开始拉取...")
            try:
                import httpx
                with httpx.stream(
                    "POST",
                    f"{self.base_url}/api/pull",
                    json={"name": self.model_name},
                    timeout=3600
                ) as response:
                    for line in response.iter_lines():
                        if line:
                            try:
                                import json
                                data = json.loads(line)
                                status = data.get("status", "")
                                if "completed" in status:
                                    logger.info(f"下载进度: {data}")
                                elif status == "success":
                                    logger.info("✅ 模型拉取成功！")
                                    return True
                            except:
                                pass
                return False
            except Exception as e:
                logger.error(f"拉取模型失败: {e}")
                return False
        
        return True
    
    def generate(
        self,
        prompt: str,
        session_history: Optional[List[Dict[str, str]]] = None,
        rag_docs: Optional[List[str]] = None
    ) -> Tuple[str, float]:
        import time
        start_time = time.time()
        
        if not self.is_available():
            logger.warning("Ollama 未运行，使用模拟回复")
            return self._mock_reply(prompt), time.time() - start_time
        
        messages = []
        
        system_prompt = "你是一个有用的AI助手。请用友好、专业的语气回答用户的问题。"
        if rag_docs and len(rag_docs) > 0:
            system_prompt += "\n\n参考资料：\n"
            for i, doc in enumerate(rag_docs, 1):
                system_prompt += f"\n[{i}] {doc}\n"
            system_prompt += "\n请根据上述参考资料回答用户问题。"
        
        messages.append({"role": "system", "content": system_prompt})
        
        if session_history:
            for msg in session_history[-5:]:
                role = msg.get("role", "user")
                content = msg.get("content", "")
                messages.append({"role": role, "content": content})
        
        messages.append({"role": "user", "content": prompt})
        
        try:
            import httpx
            response = httpx.post(
                f"{self.base_url}/api/chat",
                json={
                    "model": self.model_name,
                    "messages": messages,
                    "stream": False,
                    "options": {
                        "temperature": self.temperature,
                        "top_p": self.top_p,
                        "num_predict": self.max_tokens
                    }
                },
                timeout=120
            )
            
            if response.status_code == 200:
                data = response.json()
                reply = data["message"]["content"].strip()
                cost_time = time.time() - start_time
                logger.info(f"生成完成，耗时: {cost_time:.2f}s")
                return reply, cost_time
            else:
                logger.error(f"Ollama API错误: {response.status_code}")
                return self._mock_reply(prompt), time.time() - start_time
                
        except Exception as e:
            logger.error(f"生成失败: {e}")
            return self._mock_reply(prompt), time.time() - start_time
    
    def _mock_reply(self, prompt: str) -> str:
        import random
        replies = [
            f"感谢您的提问！这是我的回答：{prompt[:50]}...",
            f"好问题！让我想想...关于「{prompt[:30]}」，我认为...",
            f"收到！这是一个很好的问题。{prompt[:40]}是一个有趣的话题。",
            f"您好！我来帮您解答这个问题：{prompt[:40]}",
        ]
        return random.choice(replies)
    
    def get_status(self) -> Dict[str, Any]:
        return {
            "ready": self.is_available() and self.is_model_ready(),
            "provider": "ollama",
            "modelName": self.model_name,
            "baseUrl": self.base_url,
            "temperature": self.temperature,
            "maxTokens": self.max_tokens
        }
    
    def set_temperature(self, temperature: float):
        self.temperature = max(0.0, min(2.0, temperature))
    
    def set_max_tokens(self, max_tokens: int):
        self.max_tokens = max(64, min(4096, max_tokens))

class LlamaCppModelProvider(BaseModelProvider):
    """llama.cpp 模型提供商"""
    
    def __init__(
        self,
        model_path: Optional[str] = None,
        n_ctx: int = 8192,
        n_batch: int = 1024,
        n_gpu_layers: int = -1,
        lora_adapter: Optional[str] = None
    ):
        if model_path is None:
            model_path = str(Path(__file__).parent / "models" / "qwen2.5-7b-instruct-q4_k_m.gguf")
        
        self.model_path = model_path
        self.n_ctx = n_ctx
        self.n_batch = n_batch
        self.n_gpu_layers = n_gpu_layers
        self.lora_adapter = lora_adapter
        self.temperature = 0.7
        self.top_p = 0.9
        self.top_k = 40
        self.repeat_penalty = 1.1
        self.max_tokens = 2048
        self._model = None
        self._model_loaded = False
        self._load_error = None
        
        logger.info(f"LlamaCppModelProvider 初始化: {model_path}, LoRA: {lora_adapter}")
    
    def is_available(self) -> bool:
        """检查 llama-cpp-python 是否可用"""
        try:
            import llama_cpp
            return True
        except ImportError:
            return False
    
    def is_model_ready(self) -> bool:
        """检查模型是否就绪"""
        if not self.is_available():
            return False
        
        model_path = Path(self.model_path)
        if not model_path.exists():
            return False
        
        return self._model_loaded
    
    def set_lora_adapter(self, lora_adapter: Optional[str]):
        """设置LoRA适配器路径"""
        if self.lora_adapter != lora_adapter:
            self.lora_adapter = lora_adapter
            self._model_loaded = False  # 需要重新加载模型
            self._model = None
            logger.info(f"设置LoRA适配器: {lora_adapter}")
    
    def _load_model(self):
        """加载模型"""
        if self._model_loaded:
            return True
        
        try:
            logger.info("正在加载 llama.cpp 模型...")
            from llama_cpp import Llama
            
            model_path = Path(self.model_path)
            if not model_path.exists():
                self._load_error = f"模型文件不存在: {model_path}"
                logger.warning(self._load_error)
                return False
            
            logger.info(f"正在加载模型: {model_path}")
            
            # 构建加载参数
            load_kwargs = {
                "model_path": str(model_path),
                "n_ctx": self.n_ctx,
                "n_batch": self.n_batch,
                "n_gpu_layers": self.n_gpu_layers,
                "verbose": False,
                "n_threads": os.cpu_count() or 4,
            }
            
            # 如果设置了LoRA适配器，添加LoRA参数
            if self.lora_adapter:
                lora_path = Path(self.lora_adapter)
                if lora_path.exists():
                    load_kwargs["lora_adapter"] = str(lora_path)
                    logger.info(f"加载LoRA适配器: {lora_path}")
                else:
                    logger.warning(f"LoRA适配器文件不存在: {lora_path}")
            
            self._model = Llama(**load_kwargs)
            
            self._model_loaded = True
            self._load_error = None
            logger.info("✅ 模型加载成功")
            return True
            
        except ImportError:
            self._load_error = "llama-cpp-python 未安装"
            logger.error(self._load_error)
            return False
        except Exception as e:
            self._load_error = f"模型加载失败: {str(e)}"
            logger.error(self._load_error)
            return False
    
    def ensure_ready(self) -> bool:
        """确保模型就绪"""
        if not self.is_available():
            logger.error("❌ llama-cpp-python 未安装！")
            return False
        
        return self._load_model()
    
    def generate(
        self,
        prompt: str,
        session_history: Optional[List[Dict[str, str]]] = None,
        rag_docs: Optional[List[str]] = None
    ) -> Tuple[str, float]:
        import time
        start_time = time.time()
        
        if not self.ensure_ready():
            logger.warning("模型未就绪，使用模拟回复")
            return self._mock_reply(prompt), time.time() - start_time
        
        full_prompt = self._build_prompt(prompt, session_history, rag_docs)
        
        try:
            output = self._model(
                full_prompt,
                max_tokens=self.max_tokens,
                temperature=self.temperature,
                top_p=self.top_p,
                top_k=self.top_k,
                repeat_penalty=self.repeat_penalty,
                stop=["<|im_end|>", "<|endoftext|>"],
                echo=False,
            )
            
            reply = output["choices"][0]["text"].strip()
            cost_time = time.time() - start_time
            logger.info(f"生成完成，耗时: {cost_time:.2f}s")
            return reply, cost_time
            
        except Exception as e:
            logger.error(f"生成失败: {e}")
            return self._mock_reply(prompt), time.time() - start_time
    
    def _build_prompt(
        self,
        prompt: str,
        session_history: Optional[List[Dict[str, str]]],
        rag_docs: Optional[List[str]]
    ) -> str:
        system_prompt = "你是一个有用的AI助手。请用友好、专业的语气回答用户的问题。"
        
        if rag_docs and len(rag_docs) > 0:
            system_prompt += "\n\n参考资料：\n"
            for i, doc in enumerate(rag_docs, 1):
                system_prompt += f"\n[{i}] {doc}\n"
            system_prompt += "\n请根据上述参考资料回答用户问题。"
        
        chat_messages = [
            {"role": "system", "content": system_prompt}
        ]
        
        if session_history:
            for msg in session_history[-5:]:
                if msg.get("role") == "user":
                    chat_messages.append({"role": "user", "content": msg.get("content", "")})
                elif msg.get("role") == "assistant":
                    chat_messages.append({"role": "assistant", "content": msg.get("content", "")})
        
        chat_messages.append({"role": "user", "content": prompt})
        
        formatted_prompt = ""
        for msg in chat_messages:
            role = msg["role"]
            content = msg["content"]
            if role == "system":
                formatted_prompt += f"<|im_start|>system\n{content}<|im_end|>\n"
            elif role == "user":
                formatted_prompt += f"<|im_start|>user\n{content}<|im_end|>\n"
            elif role == "assistant":
                formatted_prompt += f"<|im_start|>assistant\n{content}<|im_end|>\n"
        
        formatted_prompt += "<|im_start|>assistant\n"
        return formatted_prompt
    
    def _mock_reply(self, prompt: str) -> str:
        import random
        replies = [
            f"感谢您的提问！这是我的回答：{prompt[:50]}...",
            f"好问题！让我想想...关于「{prompt[:30]}」，我认为...",
            f"收到！这是一个很好的问题。{prompt[:40]}是一个有趣的话题。",
            f"您好！我来帮您解答这个问题：{prompt[:40]}",
        ]
        return random.choice(replies)
    
    def get_status(self) -> Dict[str, Any]:
        return {
            "ready": self.is_model_ready(),
            "provider": "llama_cpp",
            "modelPath": self.model_path,
            "loraAdapter": self.lora_adapter,
            "temperature": self.temperature,
            "maxTokens": self.max_tokens,
            "nCtx": self.n_ctx,
            "loadError": self._load_error
        }
    
    def set_temperature(self, temperature: float):
        self.temperature = max(0.0, min(2.0, temperature))
    
    def set_max_tokens(self, max_tokens: int):
        self.max_tokens = max(64, min(4096, max_tokens))

class UnifiedModelManager:
    """统一模型管理器 - 支持多后端"""
    
    _instance = None
    _providers: Dict[ModelProvider, BaseModelProvider] = {}
    _current_provider: ModelProvider = ModelProvider.OLLAMA
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        if self._providers:
            return
        
        logger.info("初始化统一模型管理器")
        
        # 初始化各个提供商
        self._providers[ModelProvider.OLLAMA] = OllamaModelProvider()
        self._providers[ModelProvider.LLAMA_CPP] = LlamaCppModelProvider()
        self._providers[ModelProvider.MOCK] = MockModelProvider()
        
        # 尝试初始化Transformers+PEFT提供商
        try:
            from transformers_peft_provider import TransformersPeftModelProvider
            self._providers[ModelProvider.TRANSFORMERS_PEFT] = TransformersPeftModelProvider()
        except Exception as e:
            logger.warning(f"无法初始化TransformersPeftModelProvider: {e}")
        
        # 自动选择最佳可用提供商
        self._auto_select_provider()
    
    def _auto_select_provider(self):
        """自动选择最佳可用提供商"""
        provider_order = [
            ModelProvider.TRANSFORMERS_PEFT,  # 优先使用LoRA模型
            ModelProvider.OLLAMA,
            ModelProvider.LLAMA_CPP,
            ModelProvider.MOCK
        ]
        
        for provider in provider_order:
            if self._providers[provider].is_available():
                if self._providers[provider].ensure_ready():
                    self._current_provider = provider
                    logger.info(f"自动选择提供商: {provider.value}")
                    return
        
        self._current_provider = ModelProvider.MOCK
        logger.warning("所有提供商都不可用，使用模拟模式")
    
    def set_provider(self, provider: ModelProvider) -> bool:
        """设置当前提供商"""
        if provider not in self._providers:
            logger.error(f"未知的提供商: {provider}")
            return False
        
        if not self._providers[provider].is_available():
            logger.error(f"提供商不可用: {provider}")
            return False
        
        if not self._providers[provider].ensure_ready():
            logger.error(f"提供商模型未就绪: {provider}")
            return False
        
        self._current_provider = provider
        logger.info(f"切换到提供商: {provider.value}")
        return True
    
    def get_current_provider(self) -> ModelProvider:
        """获取当前提供商"""
        return self._current_provider
    
    def get_provider(self, provider: ModelProvider) -> BaseModelProvider:
        """获取指定提供商"""
        return self._providers[provider]
    
    def is_available(self) -> bool:
        """当前提供商是否可用"""
        return self._providers[self._current_provider].is_available()
    
    def is_model_ready(self) -> bool:
        """当前模型是否就绪"""
        return self._providers[self._current_provider].is_model_ready()
    
    def ensure_ready(self) -> bool:
        """确保当前模型就绪"""
        return self._providers[self._current_provider].ensure_ready()
    
    def generate(
        self,
        prompt: str,
        session_history: Optional[List[Dict[str, str]]] = None,
        rag_docs: Optional[List[str]] = None
    ) -> Tuple[str, float]:
        """生成回复"""
        return self._providers[self._current_provider].generate(
            prompt, session_history, rag_docs
        )
    
    def get_status(self) -> Dict[str, Any]:
        """获取状态"""
        return {
            "currentProvider": self._current_provider.value,
            "providers": {
                provider.value: self._providers[provider].get_status()
                for provider in ModelProvider
            }
        }
    
    def set_temperature(self, temperature: float):
        """设置温度"""
        self._providers[self._current_provider].set_temperature(temperature)
    
    def set_max_tokens(self, max_tokens: int):
        """设置最大token数"""
        self._providers[self._current_provider].set_max_tokens(max_tokens)
    
    def set_lora_adapter(self, lora_adapter: Optional[str]):
        """设置LoRA适配器路径"""
        # 支持TRANSFORMERS_PEFT和LLAMA_CPP提供商
        if self._current_provider in [ModelProvider.TRANSFORMERS_PEFT, ModelProvider.LLAMA_CPP]:
            provider = self._providers[self._current_provider]
            if hasattr(provider, 'set_lora_adapter'):
                provider.set_lora_adapter(lora_adapter)
                logger.info(f"设置LoRA适配器: {lora_adapter}")
            else:
                logger.warning("当前提供商不支持LoRA适配器")
        else:
            logger.warning(f"当前提供商 {self._current_provider.value} 不支持LoRA适配器")

_model_manager: Optional[UnifiedModelManager] = None

def get_model_manager() -> UnifiedModelManager:
    """获取统一模型管理器单例"""
    global _model_manager
    if _model_manager is None:
        _model_manager = UnifiedModelManager()
    return _model_manager
