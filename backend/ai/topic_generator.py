"""
选题生成器
"""
from typing import List, Dict, Any
import openai
import logging

from ..core.config import settings

logger = logging.getLogger(__name__)


class TopicGenerator:
    """选题生成器"""
    
    def __init__(self):
        self.client = openai.AsyncOpenAI(
            api_key=settings.OPENAI_API_KEY
        )
    
    async def generate_topics(self, articles: List[Dict[str, Any]], 
                            user_interests: List[str] = None) -> List[Dict[str, Any]]:
        """基于文章生成选题建议"""
        if not settings.OPENAI_API_KEY:
            logger.warning("OpenAI API密钥未配置，返回基础选题")
            return self._generate_basic_topics(articles)
        
        try:
            # 准备文章摘要
            article_summaries = []
            for article in articles[:10]:  # 限制数量避免token过多
                summary = {
                    "title": article.get("title", ""),
                    "summary": article.get("ai_summary", "") or article.get("summary", ""),
                    "category": article.get("category", ""),
                    "tags": article.get("tags", [])
                }
                article_summaries.append(summary)
            
            # 构建提示词
            interests_text = "、".join(user_interests) if user_interests else "科技热点"
            
            prompt = f"""
基于以下科技文章，为内容创作者生成有价值的选题建议。
用户特别关注：{interests_text}

文章信息：
{self._format_articles_for_prompt(article_summaries)}

请为每篇文章生成3-5个不同角度的选题建议，包括：
1. 技术分析角度
2. 市场影响角度  
3. 用户体验角度
4. 行业趋势角度
5. 投资价值角度

每个选题应该包含：
- 选题标题（吸引人的标题）
- 选题角度描述
- 建议的内容大纲要点
- 目标受众
- 预估热度（1-10分）

请用JSON格式返回结果。
"""
            
            response = await self.client.chat.completions.create(
                model=settings.OPENAI_MODEL,
                messages=[
                    {"role": "system", "content": "你是一个专业的科技内容策划专家，擅长从多个角度分析科技趋势并生成有价值的选题建议。"},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                max_tokens=2000
            )
            
            ai_response = response.choices[0].message.content
            return self._parse_topic_response(ai_response, articles)
            
        except Exception as e:
            logger.error(f"AI选题生成失败: {e}")
            return self._generate_basic_topics(articles)
    
    def _format_articles_for_prompt(self, articles: List[Dict[str, Any]]) -> str:
        """格式化文章信息用于提示词"""
        formatted = []
        for i, article in enumerate(articles, 1):
            text = f"""
文章{i}:
- 标题: {article['title']}
- 摘要: {article['summary'][:200]}...
- 分类: {article['category']}
- 标签: {', '.join(article['tags'][:5])}
"""
            formatted.append(text)
        
        return '\n'.join(formatted)
    
    def _parse_topic_response(self, response: str, articles: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """解析AI选题响应"""
        try:
            import json
            data = json.loads(response)
            
            topics = []
            
            # 处理不同格式的响应
            if isinstance(data, dict):
                for article_key, article_topics in data.items():
                    if isinstance(article_topics, list):
                        for topic in article_topics:
                            topics.append(self._format_topic(topic, articles))
            elif isinstance(data, list):
                for topic in data:
                    topics.append(self._format_topic(topic, articles))
            
            return topics[:20]  # 限制返回数量
            
        except Exception as e:
            logger.error(f"解析选题响应失败: {e}")
            return self._generate_basic_topics(articles)
    
    def _format_topic(self, topic_data: Dict[str, Any], articles: List[Dict[str, Any]]) -> Dict[str, Any]:
        """格式化单个选题"""
        return {
            "title": topic_data.get("选题标题", topic_data.get("title", "未知选题")),
            "angle": topic_data.get("选题角度", topic_data.get("angle", "")),
            "outline": topic_data.get("内容大纲", topic_data.get("outline", "")),
            "target_audience": topic_data.get("目标受众", topic_data.get("target_audience", "科技爱好者")),
            "heat_prediction": topic_data.get("预估热度", topic_data.get("heat_prediction", 5)),
            "source_articles": [article.get("title", "") for article in articles[:3]],
            "generated_at": "AI生成"
        }
    
    def _generate_basic_topics(self, articles: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """生成基础选题（无AI）"""
        topics = []
        
        # 预定义的选题角度模板
        angle_templates = [
            "技术分析：{title}的技术原理深度解析",
            "市场观察：{title}对行业的潜在影响",
            "用户体验：{title}如何改变用户习惯",
            "投资视角：{title}背后的商业价值分析",
            "趋势解读：从{title}看行业发展方向"
        ]
        
        for article in articles[:10]:
            title = article.get("title", "")
            if not title:
                continue
            
            # 简化标题用于生成选题
            clean_title = title.replace("：", "").replace(":", "")[:20]
            
            for template in angle_templates:
                topic_title = template.format(title=clean_title)
                
                topics.append({
                    "title": topic_title,
                    "angle": self._extract_angle_from_template(template),
                    "outline": self._generate_basic_outline(article),
                    "target_audience": self._determine_target_audience(article),
                    "heat_prediction": self._estimate_heat(article),
                    "source_articles": [title],
                    "generated_at": "基础生成"
                })
        
        return topics[:15]  # 返回前15个选题
    
    def _extract_angle_from_template(self, template: str) -> str:
        """从模板中提取角度描述"""
        angle_map = {
            "技术分析": "深入分析技术实现原理、优势和局限性",
            "市场观察": "分析市场反应、竞争态势和商业机会",
            "用户体验": "关注用户需求、使用场景和体验改进",
            "投资视角": "评估投资价值、风险和回报预期",
            "趋势解读": "解读行业趋势、发展方向和未来展望"
        }
        
        for key, desc in angle_map.items():
            if key in template:
                return desc
        
        return "综合分析各个方面的影响和意义"
    
    def _generate_basic_outline(self, article: Dict[str, Any]) -> str:
        """生成基础内容大纲"""
        outlines = [
            "1. 背景介绍\n2. 核心技术分析\n3. 市场影响评估\n4. 未来发展预测",
            "1. 现状概述\n2. 关键特点分析\n3. 行业对比\n4. 投资建议",
            "1. 技术原理\n2. 应用场景\n3. 优势劣势\n4. 发展前景",
            "1. 市场背景\n2. 产品特色\n3. 竞争分析\n4. 商业价值"
        ]
        
        # 根据文章分类选择合适的大纲
        category = article.get("category", "")
        if "AI" in category:
            return outlines[0]
        elif "区块链" in category:
            return outlines[1]
        elif "芯片" in category or "硬件" in category:
            return outlines[2]
        else:
            return outlines[3]
    
    def _determine_target_audience(self, article: Dict[str, Any]) -> str:
        """确定目标受众"""
        category = article.get("category", "")
        
        audience_map = {
            "AI": "AI开发者、科技爱好者、投资者",
            "区块链": "区块链从业者、投资者、科技媒体",
            "新能源": "汽车行业从业者、环保爱好者、投资者",
            "芯片": "硬件工程师、科技媒体、投资分析师",
            "生物技术": "生物医学从业者、投资者、科技媒体",
            "硬件": "消费者、科技爱好者、产品经理"
        }
        
        return audience_map.get(category, "科技爱好者、行业从业者")
    
    def _estimate_heat(self, article: Dict[str, Any]) -> int:
        """估算选题热度"""
        heat_score = article.get("heat_score", 30)
        ai_score = article.get("ai_score", 50)
        
        # 基于文章评分估算选题热度
        estimated_heat = int((heat_score + ai_score) / 20)
        return max(1, min(estimated_heat, 10))
