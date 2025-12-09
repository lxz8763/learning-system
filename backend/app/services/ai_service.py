"""
AI 服务 - 接入大模型 API
"""
from typing import Optional
import httpx

from app.core.config import settings


class AIService:
    """
    AI 服务类
    
    用于调用大模型 API 实现：
    1. 笔记内容总结
    2. 复习计划生成
    3. 知识点提取
    """
    
    def __init__(self):
        # 优先使用硅基流动
        if settings.SILICONFLOW_API_KEY:
            self.api_key = settings.SILICONFLOW_API_KEY
            self.base_url = "https://api.siliconflow.cn/v1"
        else:
            self.api_key = settings.OPENAI_API_KEY
            self.base_url = settings.OPENAI_BASE_URL or "https://api.openai.com/v1"
    
    async def chat(self, messages: list, system_prompt: str = None, max_tokens: int = 2000) -> str:
        """
        通用聊天接口
        
        Args:
            messages: 消息列表
            system_prompt: 系统提示词
            max_tokens: 最大 token 数
            
        Returns:
            str: AI 响应内容
        """
        if system_prompt:
            messages = [{"role": "system", "content": system_prompt}] + messages
        return await self._call_api(messages, max_tokens)
    
    async def _call_api(self, messages: list, max_tokens: int = 1000) -> str:
        """
        调用 AI API
        
        Args:
            messages: 消息列表
            max_tokens: 最大 token 数
            
        Returns:
            str: AI 响应内容
        """
        if not self.api_key:
            raise Exception("AI 服务未配置，请设置 SILICONFLOW_API_KEY 或 OPENAI_API_KEY")
        
        # 根据 base_url 判断使用的模型
        if "siliconflow" in self.base_url:
            model = "Qwen/Qwen2.5-7B-Instruct"
        else:
            model = "gpt-3.5-turbo"
        
        async with httpx.AsyncClient() as client:
            try:
                response = await client.post(
                    f"{self.base_url}/chat/completions",
                    headers={
                        "Authorization": f"Bearer {self.api_key}",
                        "Content-Type": "application/json"
                    },
                    json={
                        "model": model,
                        "messages": messages,
                        "max_tokens": max_tokens,
                        "temperature": 0.7
                    },
                    timeout=60.0
                )
                response.raise_for_status()
                data = response.json()
                return data["choices"][0]["message"]["content"]
            except Exception as e:
                return f"AI 服务调用失败: {str(e)}"
    
    async def summarize_content(self, content: str) -> str:
        """
        总结学习内容
        
        Args:
            content: 需要总结的内容
            
        Returns:
            str: 总结结果
        """
        messages = [
            {
                "role": "system",
                "content": "你是一个专业的学习助手，擅长总结学习内容。请用简洁的语言总结以下内容的要点，使用 Markdown 格式，包含重点标记。"
            },
            {
                "role": "user",
                "content": f"请总结以下学习笔记：\n\n{content}"
            }
        ]
        
        return await self._call_api(messages)
    
    async def generate_review_plan(
        self,
        course_name: str,
        chapters: list,
        exam_date: str,
        current_date: str
    ) -> str:
        """
        生成复习计划
        
        Args:
            course_name: 课程名称
            chapters: 章节列表
            exam_date: 考试日期
            current_date: 当前日期
            
        Returns:
            str: 复习计划
        """
        messages = [
            {
                "role": "system",
                "content": """你是一个专业的学习规划师。请根据以下信息生成一个详细的复习计划：
                1. 合理分配每天的复习内容
                2. 重点章节多安排时间
                3. 考前留出整体复习时间
                4. 使用 Markdown 格式，清晰列出每天的任务"""
            },
            {
                "role": "user",
                "content": f"""
                课程：{course_name}
                章节：{', '.join(chapters)}
                考试日期：{exam_date}
                当前日期：{current_date}
                
                请生成从现在到考试前的复习计划。
                """
            }
        ]
        
        return await self._call_api(messages, max_tokens=2000)
    
    async def extract_keywords(self, content: str) -> list:
        """
        提取关键词
        
        Args:
            content: 内容
            
        Returns:
            list: 关键词列表
        """
        messages = [
            {
                "role": "system",
                "content": "从以下内容中提取5-10个关键词，直接返回关键词列表，用逗号分隔。"
            },
            {
                "role": "user",
                "content": content
            }
        ]
        
        result = await self._call_api(messages, max_tokens=100)
        return [k.strip() for k in result.split(",")]
    
    async def explain_word(self, word: str) -> dict:
        """
        详细解释单词
        
        Args:
            word: 单词
            
        Returns:
            dict: 包含释义、例句、记忆技巧的字典
        """
        messages = [
            {
                "role": "system",
                "content": """请详细解释以下英文单词，返回 JSON 格式：
                {
                    "meaning": "中文释义",
                    "pronunciation": "音标",
                    "examples": ["例句1", "例句2"],
                    "memory_tips": "记忆技巧",
                    "related_words": ["相关词1", "相关词2"]
                }"""
            },
            {
                "role": "user",
                "content": word
            }
        ]
        
        result = await self._call_api(messages)
        
        # 尝试解析 JSON
        try:
            import json
            return json.loads(result)
        except:
            return {"meaning": result, "examples": [], "memory_tips": ""}
