"""
基础爬虫类
"""
import asyncio
import hashlib
import re
from abc import ABC, abstractmethod
from datetime import datetime, timedelta
from typing import List, Dict, Optional, Any
from urllib.parse import urljoin, urlparse
import httpx
from bs4 import BeautifulSoup
from sqlalchemy.orm import Session
import logging

from ..core.database import SessionLocal
from ..models.article import Article
from ..models.source import NewsSource

logger = logging.getLogger(__name__)


class BaseCrawler(ABC):
    """基础爬虫类"""
    
    def __init__(self, source_config: Dict[str, Any]):
        self.source_config = source_config
        self.name = source_config.get("name", "Unknown")
        self.base_url = source_config.get("base_url", "")
        self.selectors = source_config.get("selectors", {})
        self.headers = {
            "User-Agent": "TechTrendAI/1.0 (compatible; tech news crawler)",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Accept-Language": "zh-CN,zh;q=0.8,en-US;q=0.5,en;q=0.3",
            "Accept-Encoding": "gzip, deflate",
            "Connection": "keep-alive",
            "Upgrade-Insecure-Requests": "1",
        }
        self.session = None
    
    async def __aenter__(self):
        """异步上下文管理器入口"""
        self.session = httpx.AsyncClient(
            headers=self.headers,
            timeout=30.0,
            follow_redirects=True
        )
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """异步上下文管理器出口"""
        if self.session:
            await self.session.aclose()
    
    async def fetch_page(self, url: str) -> Optional[str]:
        """获取网页内容"""
        try:
            response = await self.session.get(url)
            response.raise_for_status()
            return response.text
        except Exception as e:
            logger.error(f"获取页面失败 {url}: {e}")
            return None
    
    def parse_html(self, html: str) -> BeautifulSoup:
        """解析HTML"""
        return BeautifulSoup(html, 'html.parser')
    
    def clean_text(self, text: str) -> str:
        """清理文本"""
        if not text:
            return ""
        
        # 移除多余空白字符
        text = re.sub(r'\s+', ' ', text.strip())
        
        # 移除特殊字符
        text = re.sub(r'[^\w\s\u4e00-\u9fff\u3400-\u4dbf\u20000-\u2a6df\u2a700-\u2b73f\u2b740-\u2b81f\u2b820-\u2ceaf\uf900-\ufaff\u3300-\u33ff\ufe30-\ufe4f\uf900-\ufaff\u2f800-\u2fa1f.,;:!?()[\]{}"\'`~@#$%^&*-_+=|\\/<>，。；：！？（）【】{}""''`～@#￥%…&*—_+=|、《》]', ' ', text)
        
        return text.strip()
    
    def extract_summary(self, content: str, max_length: int = 200) -> str:
        """提取摘要"""
        if not content:
            return ""
        
        # 简单的摘要提取：取前200个字符
        clean_content = self.clean_text(content)
        if len(clean_content) <= max_length:
            return clean_content
        
        # 在句号处截断
        truncated = clean_content[:max_length]
        last_period = truncated.rfind('。')
        if last_period > max_length * 0.7:  # 如果句号位置合适
            return truncated[:last_period + 1]
        
        return truncated + "..."
    
    def generate_article_hash(self, title: str, url: str) -> str:
        """生成文章哈希值用于去重"""
        content = f"{title}{url}"
        return hashlib.md5(content.encode('utf-8')).hexdigest()
    
    def is_tech_related(self, title: str, content: str = "") -> bool:
        """判断是否为科技相关内容"""
        tech_keywords = [
            "AI", "人工智能", "机器学习", "深度学习", "神经网络",
            "区块链", "比特币", "加密货币", "Web3", "元宇宙",
            "云计算", "大数据", "物联网", "5G", "6G",
            "新能源", "电动车", "自动驾驶", "智能汽车",
            "芯片", "半导体", "处理器", "GPU", "CPU",
            "软件", "开源", "编程", "算法", "数据库",
            "网络安全", "黑客", "漏洞", "加密",
            "虚拟现实", "VR", "AR", "增强现实",
            "生物技术", "基因", "医疗科技", "数字医疗",
            "量子", "机器人", "无人机", "3D打印"
        ]
        
        text = f"{title} {content}".lower()
        return any(keyword.lower() in text for keyword in tech_keywords)
    
    @abstractmethod
    async def crawl_articles(self) -> List[Dict[str, Any]]:
        """爬取文章 - 子类必须实现"""
        pass
    
    def save_articles(self, articles: List[Dict[str, Any]], source_id: int):
        """保存文章到数据库"""
        db = SessionLocal()
        try:
            saved_count = 0
            for article_data in articles:
                # 检查是否已存在
                existing = db.query(Article).filter(
                    Article.url == article_data["url"]
                ).first()
                
                if existing:
                    continue
                
                # 创建新文章
                article = Article(
                    title=article_data.get("title", ""),
                    url=article_data.get("url", ""),
                    content=article_data.get("content", ""),
                    summary=article_data.get("summary", ""),
                    source_id=source_id,
                    source_name=article_data.get("source_name", ""),
                    author=article_data.get("author", ""),
                    tags=article_data.get("tags", []),
                    publish_time=article_data.get("publish_time"),
                    is_processed=False
                )
                
                db.add(article)
                saved_count += 1
            
            db.commit()
            logger.info(f"{self.name}: 保存了 {saved_count} 篇新文章")
            
        except Exception as e:
            logger.error(f"{self.name}: 保存文章失败: {e}")
            db.rollback()
        finally:
            db.close()
    
    async def run(self, source_id: int):
        """运行爬虫"""
        logger.info(f"开始爬取 {self.name}")
        
        try:
            articles = await self.crawl_articles()
            
            if articles:
                self.save_articles(articles, source_id)
                logger.info(f"{self.name}: 爬取完成，获得 {len(articles)} 篇文章")
            else:
                logger.warning(f"{self.name}: 未获取到任何文章")
                
        except Exception as e:
            logger.error(f"{self.name}: 爬取失败: {e}")
            raise
