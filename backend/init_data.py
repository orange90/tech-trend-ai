"""
初始化数据脚本
"""
from sqlalchemy.orm import Session
from app.core.database import SessionLocal, create_tables
from app.models.source import NewsSource
from app.models.article import ArticleCategory
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def init_news_sources(db: Session):
    """初始化新闻源数据"""
    
    news_sources = [
        # 国内科技媒体
        {
            "name": "36氪",
            "name_en": "36Kr",
            "url": "https://36kr.com/",
            "base_url": "https://36kr.com",
            "source_type": "domestic",
            "category": "tech_news",
            "crawler_config": {
                "encoding": "utf-8",
                "delay": 2
            },
            "selectors": {
                "article_links": "a.item-title-link",
                "title": "h1.article-title",
                "content": ".article-content",
                "author": ".by-author"
            },
            "crawl_interval": 3600,
            "max_pages": 3,
            "source_weight": 1.2
        },
        {
            "name": "虎嗅",
            "name_en": "Huxiu",
            "url": "https://www.huxiu.com/",
            "base_url": "https://www.huxiu.com",
            "source_type": "domestic",
            "category": "tech_news",
            "crawler_config": {
                "encoding": "utf-8",
                "delay": 2
            },
            "selectors": {
                "article_links": "a[href*='/article/']",
                "title": "h1",
                "content": ".article-content-wrap",
                "author": ".author-name"
            },
            "crawl_interval": 3600,
            "max_pages": 3,
            "source_weight": 1.1
        },
        {
            "name": "钛媒体",
            "name_en": "TMTPost",
            "url": "https://www.tmtpost.com/",
            "base_url": "https://www.tmtpost.com",
            "source_type": "domestic",
            "category": "tech_news",
            "crawler_config": {
                "encoding": "utf-8",
                "delay": 2
            },
            "selectors": {
                "article_links": "a[href*='/post/']",
                "title": "h1.article-title",
                "content": ".article-content",
                "author": ".author-info"
            },
            "crawl_interval": 3600,
            "max_pages": 3,
            "source_weight": 1.0
        },
        {
            "name": "雷锋网",
            "name_en": "Leiphone",
            "url": "https://www.leiphone.com/",
            "base_url": "https://www.leiphone.com",
            "source_type": "domestic",
            "category": "tech_news",
            "crawler_config": {
                "encoding": "utf-8",
                "delay": 2
            },
            "selectors": {
                "article_links": "a[href*='/news/']",
                "title": "h1",
                "content": ".article-content",
                "author": ".author"
            },
            "crawl_interval": 3600,
            "max_pages": 3,
            "source_weight": 1.0
        },
        {
            "name": "IT之家",
            "name_en": "ITHome",
            "url": "https://www.ithome.com/",
            "base_url": "https://www.ithome.com",
            "source_type": "domestic",
            "category": "tech_news",
            "crawler_config": {
                "encoding": "utf-8",
                "delay": 2
            },
            "selectors": {
                "article_links": "a[href*='/0/']",
                "title": "h1",
                "content": "#paragraph",
                "author": ".author"
            },
            "crawl_interval": 3600,
            "max_pages": 3,
            "source_weight": 1.0
        },
        
        # 国外科技媒体
        {
            "name": "TechCrunch",
            "name_en": "TechCrunch",
            "url": "https://techcrunch.com/",
            "base_url": "https://techcrunch.com",
            "source_type": "foreign",
            "category": "tech_news",
            "crawler_config": {
                "encoding": "utf-8",
                "delay": 3
            },
            "selectors": {
                "article_links": ".post-block__title__link",
                "title": "h1",
                "content": ".article-content",
                "author": ".article__byline"
            },
            "crawl_interval": 3600,
            "max_pages": 3,
            "source_weight": 1.3
        },
        {
            "name": "The Verge",
            "name_en": "The Verge",
            "url": "https://www.theverge.com/",
            "base_url": "https://www.theverge.com",
            "source_type": "foreign",
            "category": "tech_news",
            "crawler_config": {
                "encoding": "utf-8",
                "delay": 3
            },
            "selectors": {
                "article_links": "a[data-analytics-link='article']",
                "title": "h1",
                "content": ".duet--article--article-body",
                "author": ".c-byline__author-name"
            },
            "crawl_interval": 3600,
            "max_pages": 3,
            "source_weight": 1.2
        },
        {
            "name": "Ars Technica",
            "name_en": "Ars Technica",
            "url": "https://arstechnica.com/",
            "base_url": "https://arstechnica.com",
            "source_type": "foreign",
            "category": "tech_news",
            "crawler_config": {
                "encoding": "utf-8",
                "delay": 3
            },
            "selectors": {
                "article_links": "h2 a",
                "title": "h1",
                "content": ".post-content",
                "author": ".byline"
            },
            "crawl_interval": 3600,
            "max_pages": 3,
            "source_weight": 1.1
        },
        {
            "name": "Wired",
            "name_en": "Wired",
            "url": "https://www.wired.com/",
            "base_url": "https://www.wired.com",
            "source_type": "foreign",
            "category": "tech_news",
            "crawler_config": {
                "encoding": "utf-8",
                "delay": 3
            },
            "selectors": {
                "article_links": "a[data-testid='ContentHeaderHed']",
                "title": "h1",
                "content": ".ArticleBodyComponent",
                "author": ".BaseWrap-sc-UAjs5"
            },
            "crawl_interval": 3600,
            "max_pages": 3,
            "source_weight": 1.1
        },
        {
            "name": "MIT Technology Review",
            "name_en": "MIT Technology Review",
            "url": "https://www.technologyreview.com/",
            "base_url": "https://www.technologyreview.com",
            "source_type": "foreign",
            "category": "tech_news",
            "crawler_config": {
                "encoding": "utf-8",
                "delay": 3
            },
            "selectors": {
                "article_links": "a.teaserItem__title",
                "title": "h1",
                "content": ".content",
                "author": ".byline__author"
            },
            "crawl_interval": 3600,
            "max_pages": 3,
            "source_weight": 1.2
        }
    ]
    
    for source_data in news_sources:
        existing = db.query(NewsSource).filter(NewsSource.name == source_data["name"]).first()
        if not existing:
            source = NewsSource(**source_data)
            db.add(source)
            logger.info(f"添加新闻源: {source_data['name']}")
    
    db.commit()


def init_categories(db: Session):
    """初始化文章分类"""
    
    categories = [
        {
            "name": "人工智能",
            "name_en": "AI",
            "description": "人工智能、机器学习、深度学习相关资讯",
            "weight": 1.5
        },
        {
            "name": "区块链",
            "name_en": "Blockchain",
            "description": "区块链、加密货币、Web3相关资讯",
            "weight": 1.2
        },
        {
            "name": "新能源",
            "name_en": "New Energy",
            "description": "电动车、新能源技术相关资讯",
            "weight": 1.3
        },
        {
            "name": "芯片",
            "name_en": "Chip",
            "description": "芯片、半导体、处理器相关资讯",
            "weight": 1.4
        },
        {
            "name": "生物技术",
            "name_en": "Biotech",
            "description": "生物技术、基因工程、医疗科技相关资讯",
            "weight": 1.1
        },
        {
            "name": "硬件设备",
            "name_en": "Hardware",
            "description": "硬件设备、消费电子相关资讯",
            "weight": 1.0
        },
        {
            "name": "软件应用",
            "name_en": "Software",
            "description": "软件、应用程序、开发技术相关资讯",
            "weight": 1.0
        },
        {
            "name": "云计算",
            "name_en": "Cloud Computing",
            "description": "云计算、云服务相关资讯",
            "weight": 1.1
        },
        {
            "name": "5G通信",
            "name_en": "5G",
            "description": "5G、通信技术相关资讯",
            "weight": 1.0
        },
        {
            "name": "物联网",
            "name_en": "IoT",
            "description": "物联网、智能设备相关资讯",
            "weight": 0.9
        },
        {
            "name": "其他",
            "name_en": "Others",
            "description": "其他科技相关资讯",
            "weight": 0.8
        }
    ]
    
    for category_data in categories:
        existing = db.query(ArticleCategory).filter(ArticleCategory.name == category_data["name"]).first()
        if not existing:
            category = ArticleCategory(**category_data)
            db.add(category)
            logger.info(f"添加分类: {category_data['name']}")
    
    db.commit()


def main():
    """主函数"""
    logger.info("开始初始化数据...")
    
    # 创建表
    create_tables()
    
    # 初始化数据
    db = SessionLocal()
    try:
        init_categories(db)
        init_news_sources(db)
        logger.info("数据初始化完成！")
    except Exception as e:
        logger.error(f"数据初始化失败: {e}")
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    main()
