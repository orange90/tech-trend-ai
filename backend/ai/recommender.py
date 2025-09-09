"""
内容推荐系统
"""
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import logging

from ..core.database import SessionLocal
from ..models.user import User, UserPreference
from ..models.article import Article, UserArticleInteraction

logger = logging.getLogger(__name__)


class ContentRecommender:
    """内容推荐系统"""
    
    def __init__(self):
        self.vectorizer = TfidfVectorizer(
            max_features=1000,
            stop_words='english',
            ngram_range=(1, 2)
        )
    
    def recommend_articles(self, user_id: int, limit: int = 20) -> List[Dict[str, Any]]:
        """为用户推荐文章"""
        db = SessionLocal()
        try:
            user = db.query(User).filter(User.id == user_id).first()
            if not user or not user.preferences:
                return self._get_trending_articles(db, limit)
            
            # 获取用户偏好
            preferences = user.preferences
            
            # 获取用户历史交互
            interactions = db.query(UserArticleInteraction).filter(
                UserArticleInteraction.user_id == user_id
            ).all()
            
            # 获取候选文章
            candidate_articles = self._get_candidate_articles(db, preferences)
            
            if not candidate_articles:
                return self._get_trending_articles(db, limit)
            
            # 计算推荐分数
            scored_articles = self._calculate_recommendation_scores(
                candidate_articles, preferences, interactions
            )
            
            # 排序并返回
            scored_articles.sort(key=lambda x: x["score"], reverse=True)
            
            return [self._format_article_recommendation(article) 
                   for article in scored_articles[:limit]]
                   
        except Exception as e:
            logger.error(f"推荐生成失败: {e}")
            return self._get_trending_articles(db, limit)
        finally:
            db.close()
    
    def _get_candidate_articles(self, db, preferences: UserPreference) -> List[Article]:
        """获取候选文章"""
        # 基础查询：最近7天的文章
        recent_date = datetime.utcnow() - timedelta(days=7)
        query = db.query(Article).filter(
            Article.created_at >= recent_date,
            Article.is_published == True,
            Article.ai_score >= preferences.heat_threshold
        )
        
        # 根据用户偏好筛选新闻源
        if preferences.preferred_sources:
            query = query.filter(Article.source_id.in_(preferences.preferred_sources))
        
        if preferences.excluded_sources:
            query = query.filter(~Article.source_id.in_(preferences.excluded_sources))
        
        # 按AI分数排序，获取候选文章
        articles = query.order_by(Article.ai_score.desc()).limit(100).all()
        
        return articles
    
    def _calculate_recommendation_scores(self, articles: List[Article], 
                                       preferences: UserPreference,
                                       interactions: List[UserArticleInteraction]) -> List[Dict[str, Any]]:
        """计算推荐分数"""
        scored_articles = []
        
        # 用户兴趣标签权重
        interest_weights = {tag: 1.0 for tag in preferences.interest_tags}
        
        # 根据历史交互调整权重
        interaction_tags = {}
        for interaction in interactions:
            if hasattr(interaction, 'article') and interaction.article.tags:
                for tag in interaction.article.tags:
                    interaction_tags[tag] = interaction_tags.get(tag, 0) + 1
        
        # 调整兴趣权重
        for tag, count in interaction_tags.items():
            if tag in interest_weights:
                interest_weights[tag] *= (1 + count * 0.1)  # 交互越多权重越高
        
        for article in articles:
            score = self._calculate_article_score(article, preferences, interest_weights)
            
            scored_articles.append({
                "article": article,
                "score": score,
                "reasons": self._get_recommendation_reasons(article, preferences, interest_weights)
            })
        
        return scored_articles
    
    def _calculate_article_score(self, article: Article, preferences: UserPreference,
                               interest_weights: Dict[str, float]) -> float:
        """计算单篇文章的推荐分数"""
        score = 0.0
        
        # 基础分数：AI评分
        score += article.ai_score * 0.3
        
        # 热度分数
        score += article.heat_score * 0.25
        
        # 趋势分数
        score += article.trend_score * 0.2
        
        # 兴趣匹配分数
        interest_score = 0
        if article.tags:
            matched_interests = set(article.tags) & set(preferences.interest_tags)
            for tag in matched_interests:
                interest_score += interest_weights.get(tag, 1.0)
        
        score += min(interest_score * 5, 25)  # 兴趣匹配最多加25分
        
        # 时效性分数
        if article.created_at:
            hours_old = (datetime.utcnow() - article.created_at).total_seconds() / 3600
            timeliness_score = max(0, 100 - hours_old * 2)  # 2小时减1分
            score += timeliness_score * (preferences.timeliness_weight / 100) * 0.15
        
        # 语言偏好
        if preferences.language_preference == "chinese" and self._is_chinese_content(article):
            score *= 1.1
        elif preferences.language_preference == "english" and self._is_english_content(article):
            score *= 1.1
        
        return min(score, 100.0)
    
    def _get_recommendation_reasons(self, article: Article, preferences: UserPreference,
                                 interest_weights: Dict[str, float]) -> List[str]:
        """获取推荐理由"""
        reasons = []
        
        # AI评分高
        if article.ai_score >= 80:
            reasons.append("AI评分很高")
        elif article.ai_score >= 60:
            reasons.append("AI评分较高")
        
        # 热度高
        if article.heat_score >= 70:
            reasons.append("当前热度很高")
        
        # 趋势性强
        if article.trend_score >= 70:
            reasons.append("具有很强的趋势性")
        
        # 兴趣匹配
        if article.tags:
            matched_interests = set(article.tags) & set(preferences.interest_tags)
            if matched_interests:
                reasons.append(f"匹配你的兴趣：{', '.join(list(matched_interests)[:3])}")
        
        # 时效性
        if article.created_at:
            hours_old = (datetime.utcnow() - article.created_at).total_seconds() / 3600
            if hours_old < 6:
                reasons.append("最新发布")
            elif hours_old < 24:
                reasons.append("今日发布")
        
        return reasons
    
    def _is_chinese_content(self, article: Article) -> bool:
        """判断是否为中文内容"""
        import re
        text = f"{article.title} {article.content or ''}"[:500]
        chinese_chars = re.findall(r'[\u4e00-\u9fff]', text)
        return len(chinese_chars) / max(len(text), 1) > 0.3
    
    def _is_english_content(self, article: Article) -> bool:
        """判断是否为英文内容"""
        import re
        text = f"{article.title} {article.content or ''}"[:500]
        english_chars = re.findall(r'[a-zA-Z]', text)
        return len(english_chars) / max(len(text), 1) > 0.5
    
    def _get_trending_articles(self, db, limit: int) -> List[Dict[str, Any]]:
        """获取热门文章（默认推荐）"""
        articles = db.query(Article).filter(
            Article.is_published == True
        ).order_by(
            Article.heat_score.desc(),
            Article.ai_score.desc()
        ).limit(limit).all()
        
        return [self._format_article_recommendation_simple(article) for article in articles]
    
    def _format_article_recommendation(self, scored_article: Dict[str, Any]) -> Dict[str, Any]:
        """格式化推荐结果"""
        article = scored_article["article"]
        
        return {
            "id": article.id,
            "title": article.title,
            "url": article.url,
            "summary": article.ai_summary or article.summary,
            "source_name": article.source_name,
            "tags": article.tags,
            "ai_score": article.ai_score,
            "heat_score": article.heat_score,
            "trend_score": article.trend_score,
            "recommendation_score": scored_article["score"],
            "reasons": scored_article["reasons"],
            "publish_time": article.publish_time.isoformat() if article.publish_time else None,
            "created_at": article.created_at.isoformat() if article.created_at else None
        }
    
    def _format_article_recommendation_simple(self, article: Article) -> Dict[str, Any]:
        """简单格式化推荐结果"""
        return {
            "id": article.id,
            "title": article.title,
            "url": article.url,
            "summary": article.ai_summary or article.summary,
            "source_name": article.source_name,
            "tags": article.tags,
            "ai_score": article.ai_score,
            "heat_score": article.heat_score,
            "trend_score": article.trend_score,
            "recommendation_score": article.ai_score,
            "reasons": ["热门内容"],
            "publish_time": article.publish_time.isoformat() if article.publish_time else None,
            "created_at": article.created_at.isoformat() if article.created_at else None
        }
    
    def update_user_interaction(self, user_id: int, article_id: int, interaction_type: str):
        """更新用户交互记录"""
        db = SessionLocal()
        try:
            interaction = UserArticleInteraction(
                user_id=user_id,
                article_id=article_id,
                interaction_type=interaction_type
            )
            db.add(interaction)
            db.commit()
            
        except Exception as e:
            logger.error(f"记录用户交互失败: {e}")
            db.rollback()
        finally:
            db.close()
