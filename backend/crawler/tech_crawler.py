"""
科技网站爬虫
"""
import asyncio
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
from urllib.parse import urljoin
import re
import logging

from .base_crawler import BaseCrawler

logger = logging.getLogger(__name__)


class TechCrawler(BaseCrawler):
    """科技网站爬虫"""
    
    async def crawl_articles(self) -> List[Dict[str, Any]]:
        """爬取科技文章"""
        articles = []
        
        # 根据不同网站使用不同的爬取策略
        if "36kr.com" in self.base_url:
            articles = await self._crawl_36kr()
        elif "huxiu.com" in self.base_url:
            articles = await self._crawl_huxiu()
        elif "tmtpost.com" in self.base_url:
            articles = await self._crawl_tmtpost()
        elif "leiphone.com" in self.base_url:
            articles = await self._crawl_leiphone()
        elif "ithome.com" in self.base_url:
            articles = await self._crawl_ithome()
        elif "techcrunch.com" in self.base_url:
            articles = await self._crawl_techcrunch()
        elif "theverge.com" in self.base_url:
            articles = await self._crawl_theverge()
        else:
            articles = await self._crawl_generic()
        
        # 过滤科技相关文章
        tech_articles = []
        for article in articles:
            if self.is_tech_related(article.get("title", ""), article.get("content", "")):
                tech_articles.append(article)
        
        return tech_articles
    
    async def _crawl_36kr(self) -> List[Dict[str, Any]]:
        """爬取36氪"""
        articles = []
        
        try:
            # 36氪首页
            html = await self.fetch_page("https://36kr.com/")
            if not html:
                return articles
            
            soup = self.parse_html(html)
            
            # 查找文章链接
            article_links = soup.find_all('a', class_='item-title-link')
            
            for link in article_links[:20]:  # 限制爬取数量
                title = link.get_text(strip=True)
                href = link.get('href')
                
                if not href or not title:
                    continue
                
                url = urljoin("https://36kr.com/", href)
                
                # 获取文章详情
                article_detail = await self._fetch_article_detail(url)
                if article_detail:
                    article_detail.update({
                        "title": title,
                        "url": url,
                        "source_name": "36氪"
                    })
                    articles.append(article_detail)
                    
                # 添加延迟避免被封
                await asyncio.sleep(1)
                
        except Exception as e:
            logger.error(f"爬取36氪失败: {e}")
        
        return articles
    
    async def _crawl_huxiu(self) -> List[Dict[str, Any]]:
        """爬取虎嗅"""
        articles = []
        
        try:
            html = await self.fetch_page("https://www.huxiu.com/")
            if not html:
                return articles
            
            soup = self.parse_html(html)
            
            # 查找文章链接
            article_links = soup.find_all('a', href=re.compile(r'/article/\d+'))
            
            for link in article_links[:15]:
                title_elem = link.find('h3') or link.find('h4') or link
                title = title_elem.get_text(strip=True) if title_elem else ""
                
                if not title:
                    continue
                
                href = link.get('href')
                url = urljoin("https://www.huxiu.com/", href)
                
                article_detail = await self._fetch_article_detail(url)
                if article_detail:
                    article_detail.update({
                        "title": title,
                        "url": url,
                        "source_name": "虎嗅"
                    })
                    articles.append(article_detail)
                
                await asyncio.sleep(1)
                
        except Exception as e:
            logger.error(f"爬取虎嗅失败: {e}")
        
        return articles
    
    async def _crawl_techcrunch(self) -> List[Dict[str, Any]]:
        """爬取TechCrunch"""
        articles = []
        
        try:
            html = await self.fetch_page("https://techcrunch.com/")
            if not html:
                return articles
            
            soup = self.parse_html(html)
            
            # 查找文章链接
            article_links = soup.find_all('a', class_='post-block__title__link')
            
            for link in article_links[:15]:
                title = link.get_text(strip=True)
                url = link.get('href')
                
                if not url or not title:
                    continue
                
                article_detail = await self._fetch_article_detail(url)
                if article_detail:
                    article_detail.update({
                        "title": title,
                        "url": url,
                        "source_name": "TechCrunch"
                    })
                    articles.append(article_detail)
                
                await asyncio.sleep(1)
                
        except Exception as e:
            logger.error(f"爬取TechCrunch失败: {e}")
        
        return articles
    
    async def _crawl_generic(self) -> List[Dict[str, Any]]:
        """通用爬取方法"""
        articles = []
        
        try:
            html = await self.fetch_page(self.base_url)
            if not html:
                return articles
            
            soup = self.parse_html(html)
            
            # 通用的文章链接查找
            selectors = [
                'a[href*="article"]',
                'a[href*="news"]',
                'a[href*="post"]',
                '.article-title a',
                '.news-title a',
                '.post-title a',
                'h2 a',
                'h3 a'
            ]
            
            links = []
            for selector in selectors:
                found_links = soup.select(selector)
                if found_links:
                    links = found_links[:20]
                    break
            
            for link in links:
                title = link.get_text(strip=True)
                href = link.get('href')
                
                if not href or not title:
                    continue
                
                url = urljoin(self.base_url, href)
                
                articles.append({
                    "title": title,
                    "url": url,
                    "source_name": self.name,
                    "content": "",
                    "summary": self.extract_summary(title),
                    "author": "",
                    "tags": [],
                    "publish_time": datetime.now()
                })
                
        except Exception as e:
            logger.error(f"通用爬取失败: {e}")
        
        return articles
    
    async def _fetch_article_detail(self, url: str) -> Optional[Dict[str, Any]]:
        """获取文章详情"""
        try:
            html = await self.fetch_page(url)
            if not html:
                return None
            
            soup = self.parse_html(html)
            
            # 尝试提取内容
            content_selectors = [
                '.article-content',
                '.post-content',
                '.content',
                'article',
                '.entry-content',
                '[class*="content"]'
            ]
            
            content = ""
            for selector in content_selectors:
                content_elem = soup.select_one(selector)
                if content_elem:
                    content = content_elem.get_text(strip=True)
                    break
            
            # 尝试提取作者
            author_selectors = [
                '.author',
                '.by-author',
                '[class*="author"]',
                '.byline'
            ]
            
            author = ""
            for selector in author_selectors:
                author_elem = soup.select_one(selector)
                if author_elem:
                    author = author_elem.get_text(strip=True)
                    break
            
            # 尝试提取发布时间
            time_selectors = [
                'time',
                '.publish-time',
                '.date',
                '[class*="time"]',
                '[class*="date"]'
            ]
            
            publish_time = datetime.now()
            for selector in time_selectors:
                time_elem = soup.select_one(selector)
                if time_elem:
                    time_text = time_elem.get('datetime') or time_elem.get_text(strip=True)
                    # 这里可以添加更复杂的时间解析逻辑
                    break
            
            return {
                "content": self.clean_text(content),
                "summary": self.extract_summary(content),
                "author": self.clean_text(author),
                "tags": [],
                "publish_time": publish_time
            }
            
        except Exception as e:
            logger.error(f"获取文章详情失败 {url}: {e}")
            return None
    
    # 其他网站的具体实现方法...
    async def _crawl_tmtpost(self) -> List[Dict[str, Any]]:
        """爬取钛媒体 - 占位符实现"""
        return await self._crawl_generic()
    
    async def _crawl_leiphone(self) -> List[Dict[str, Any]]:
        """爬取雷锋网 - 占位符实现"""
        return await self._crawl_generic()
    
    async def _crawl_ithome(self) -> List[Dict[str, Any]]:
        """爬取IT之家 - 占位符实现"""
        return await self._crawl_generic()
    
    async def _crawl_theverge(self) -> List[Dict[str, Any]]:
        """爬取The Verge - 占位符实现"""
        return await self._crawl_generic()
