"""
内容分析器
"""
import asyncio
import re
from typing import List, Dict, Any, Optional, Tuple
from datetime import datetime, timedelta
import openai
import logging

from ..core.config import settings
from ..models.article import Article

logger = logging.getLogger(__name__)


class ContentAnalyzer:
    """内容分析器"""
    
    def __init__(self):
        self.client = openai.AsyncOpenAI(
            api_key=settings.OPENAI_API_KEY
        )
        self.tech_categories = {
            "AI": ["人工智能", "机器学习", "深度学习", "神经网络", "GPT", "ChatGPT", "LLM"],
            "区块链": ["区块链", "比特币", "加密货币", "Web3", "NFT", "DeFi", "以太坊"],
            "新能源": ["电动车", "新能源", "特斯拉", "比亚迪", "锂电池", "太阳能", "风能"],
            "芯片": ["芯片", "半导体", "处理器", "GPU", "CPU", "英伟达", "AMD", "英特尔"],
            "生物技术": ["生物技术", "基因", "医疗", "制药", "生命科学", "生物工程"],
            "硬件": ["硬件", "手机", "电脑", "平板", "智能设备", "苹果", "小米", "华为"],
            "软件": ["软件", "应用", "程序", "开发", "编程", "代码", "开源"],
            "云计算": ["云计算", "云服务", "AWS", "阿里云", "腾讯云", "微软云"],
            "5G": ["5G", "6G", "通信", "网络", "运营商", "电信"],
            "物联网": ["物联网", "IoT", "智能家居", "工业互联网", "边缘计算"]
        }
    
    async def analyze_article(self, article: Article) -> Dict[str, Any]:
        """分析单篇文章"""
        try:
            # 基础分析
            basic_analysis = self._basic_analysis(article)
            
            # AI深度分析
            ai_analysis = await self._ai_analysis(article)
            
            # 热度评分
            heat_score = self._calculate_heat_score(article, basic_analysis)
            
            # 趋势评分
            trend_score = await self._calculate_trend_score(article, ai_analysis)
            
            # 综合AI评分
            ai_score = self._calculate_ai_score(basic_analysis, ai_analysis, heat_score, trend_score)
            
            return {
                "ai_score": ai_score,
                "heat_score": heat_score,
                "trend_score": trend_score,
                "ai_summary": ai_analysis.get("summary", ""),
                "topic_angles": ai_analysis.get("topic_angles", []),
                "content_outline": ai_analysis.get("outline", ""),
                "related_keywords": ai_analysis.get("keywords", []),
                "category": basic_analysis.get("category", "其他"),
                "tags": basic_analysis.get("tags", [])
            }
            
        except Exception as e:
            logger.error(f"文章分析失败: {e}")
            return self._default_analysis()
    
    def _basic_analysis(self, article: Article) -> Dict[str, Any]:
        """基础内容分析"""
        title = article.title or ""
        content = article.content or ""
        text = f"{title} {content}".lower()
        
        # 分类判断
        category = "其他"
        category_scores = {}
        
        for cat, keywords in self.tech_categories.items():
            score = sum(1 for keyword in keywords if keyword.lower() in text)
            if score > 0:
                category_scores[cat] = score
        
        if category_scores:
            category = max(category_scores.keys(), key=lambda x: category_scores[x])
        
        # 标签提取
        tags = []
        for cat, keywords in self.tech_categories.items():
            for keyword in keywords:
                if keyword.lower() in text:
                    tags.append(keyword)
        
        tags = list(set(tags))[:10]  # 限制标签数量
        
        # 内容质量评估
        quality_indicators = {
            "title_length": 20 <= len(title) <= 100,
            "content_length": len(content) >= 500,
            "has_keywords": len(tags) > 0,
            "title_quality": self._assess_title_quality(title)
        }
        
        quality_score = sum(quality_indicators.values()) / len(quality_indicators) * 100
        
        return {
            "category": category,
            "tags": tags,
            "quality_score": quality_score,
            "category_scores": category_scores,
            "content_length": len(content),
            "title_length": len(title)
        }
    
    def _assess_title_quality(self, title: str) -> bool:
        """评估标题质量"""
        if not title:
            return False
        
        # 检查是否包含吸引人的元素
        engaging_patterns = [
            r'如何|怎么|为什么|什么是',  # 疑问词
            r'突破|创新|革命|颠覆|首次',  # 突破性词汇
            r'发布|推出|上线|面世',  # 新品词汇
            r'深度|详解|解析|全面',  # 深度词汇
            r'独家|曝光|揭秘|内幕',  # 独家词汇
        ]
        
        return any(re.search(pattern, title) for pattern in engaging_patterns)
    
    async def _ai_analysis(self, article: Article) -> Dict[str, Any]:
        """AI深度分析"""
        if not settings.OPENAI_API_KEY:
            logger.warning("OpenAI API密钥未配置，跳过AI分析")
            return self._default_ai_analysis()
        
        try:
            title = article.title or ""
            content = article.content or ""
            
            # 准备提示词
            prompt = f"""
请分析以下科技文章，提供详细的分析结果：

标题：{title}
内容：{content[:2000]}...

请提供以下分析：
1. 文章摘要（100字以内）
2. 选题角度建议（3-5个不同角度）
3. 内容大纲（主要观点）
4. 相关关键词（5-10个）
5. 创新程度评分（1-10分）
6. 影响力评分（1-10分）

请用JSON格式返回结果。
"""
            
            response = await self.client.chat.completions.create(
                model=settings.OPENAI_MODEL,
                messages=[
                    {"role": "system", "content": "你是一个专业的科技内容分析专家。"},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3
            )
            
            # 解析AI响应
            ai_response = response.choices[0].message.content
            return self._parse_ai_response(ai_response)
            
        except Exception as e:
            logger.error(f"AI分析失败: {e}")
            return self._default_ai_analysis()
    
    def _parse_ai_response(self, response: str) -> Dict[str, Any]:
        """解析AI响应"""
        try:
            import json
            # 尝试解析JSON响应
            data = json.loads(response)
            return {
                "summary": data.get("摘要", data.get("summary", "")),
                "topic_angles": data.get("选题角度", data.get("topic_angles", [])),
                "outline": data.get("内容大纲", data.get("outline", "")),
                "keywords": data.get("关键词", data.get("keywords", [])),
                "innovation_score": data.get("创新程度", data.get("innovation_score", 5)),
                "impact_score": data.get("影响力", data.get("impact_score", 5))
            }
        except:
            # 如果JSON解析失败，使用简单的文本解析
            return {
                "summary": response[:200] if response else "",
                "topic_angles": [],
                "outline": "",
                "keywords": [],
                "innovation_score": 5,
                "impact_score": 5
            }
    
    def _calculate_heat_score(self, article: Article, basic_analysis: Dict[str, Any]) -> float:
        """计算热度评分"""
        score = 0.0
        
        # 基于统计数据的热度（如果有的话）
        if hasattr(article, 'view_count') and article.view_count:
            score += min(article.view_count / 1000, 30)
        
        if hasattr(article, 'like_count') and article.like_count:
            score += min(article.like_count / 100, 20)
        
        if hasattr(article, 'comment_count') and article.comment_count:
            score += min(article.comment_count / 50, 20)
        
        # 基于内容质量
        score += basic_analysis.get("quality_score", 0) * 0.3
        
        # 基于时效性
        if article.publish_time:
            hours_old = (datetime.utcnow() - article.publish_time).total_seconds() / 3600
            if hours_old < 24:
                score += 20  # 24小时内的文章加分
            elif hours_old < 72:
                score += 10  # 72小时内的文章少量加分
        
        # 基于分类热度
        category_weights = {
            "AI": 1.2,
            "区块链": 1.1,
            "新能源": 1.15,
            "芯片": 1.1,
            "其他": 1.0
        }
        
        category = basic_analysis.get("category", "其他")
        score *= category_weights.get(category, 1.0)
        
        return min(score, 100.0)
    
    async def _calculate_trend_score(self, article: Article, ai_analysis: Dict[str, Any]) -> float:
        """计算趋势预测评分"""
        score = 50.0  # 基础分数
        
        # 基于AI分析的创新性和影响力
        innovation_score = ai_analysis.get("innovation_score", 5)
        impact_score = ai_analysis.get("impact_score", 5)
        
        score += (innovation_score - 5) * 5  # 创新性影响
        score += (impact_score - 5) * 5     # 影响力影响
        
        # 基于关键词热度
        keywords = ai_analysis.get("keywords", [])
        trending_keywords = ["GPT", "AI", "人工智能", "ChatGPT", "自动驾驶", "新能源"]
        
        for keyword in keywords:
            if any(trend_word in keyword for trend_word in trending_keywords):
                score += 5
        
        return min(max(score, 0), 100.0)
    
    def _calculate_ai_score(self, basic_analysis: Dict[str, Any], ai_analysis: Dict[str, Any], 
                          heat_score: float, trend_score: float) -> float:
        """计算综合AI评分"""
        # 权重分配
        weights = {
            "quality": 0.25,      # 内容质量
            "heat": 0.35,         # 热度分数
            "trend": 0.25,        # 趋势分数
            "innovation": 0.15    # 创新性
        }
        
        quality_score = basic_analysis.get("quality_score", 0)
        innovation_score = ai_analysis.get("innovation_score", 5) * 10
        
        total_score = (
            quality_score * weights["quality"] +
            heat_score * weights["heat"] +
            trend_score * weights["trend"] +
            innovation_score * weights["innovation"]
        )
        
        return min(total_score, 100.0)
    
    def _default_analysis(self) -> Dict[str, Any]:
        """默认分析结果"""
        return {
            "ai_score": 50.0,
            "heat_score": 30.0,
            "trend_score": 40.0,
            "ai_summary": "",
            "topic_angles": [],
            "content_outline": "",
            "related_keywords": [],
            "category": "其他",
            "tags": []
        }
    
    def _default_ai_analysis(self) -> Dict[str, Any]:
        """默认AI分析结果"""
        return {
            "summary": "",
            "topic_angles": [],
            "outline": "",
            "keywords": [],
            "innovation_score": 5,
            "impact_score": 5
        }
