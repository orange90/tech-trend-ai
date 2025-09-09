"""
邮件服务
"""
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
from typing import List, Dict, Any, Optional
import logging
from datetime import datetime

from ..core.config import settings

logger = logging.getLogger(__name__)


class EmailService:
    """邮件服务类"""
    
    def __init__(self):
        self.smtp_host = settings.SMTP_HOST
        self.smtp_port = settings.SMTP_PORT
        self.smtp_user = settings.SMTP_USER
        self.smtp_password = settings.SMTP_PASSWORD
        self.from_email = settings.FROM_EMAIL
        
    def send_daily_digest(self, to_email: str, user_name: str, 
                         content: Dict[str, Any]) -> bool:
        """发送每日科技热点摘要邮件"""
        try:
            # 创建邮件
            msg = MIMEMultipart('alternative')
            msg['Subject'] = content['email_content']['subject']
            msg['From'] = self.from_email
            msg['To'] = to_email
            
            # 生成HTML内容
            html_content = self._generate_daily_digest_html(user_name, content['email_content'])
            
            # 生成纯文本内容
            text_content = content['text_content']
            
            # 添加内容
            part1 = MIMEText(text_content, 'plain', 'utf-8')
            part2 = MIMEText(html_content, 'html', 'utf-8')
            
            msg.attach(part1)
            msg.attach(part2)
            
            # 发送邮件
            return self._send_email(msg)
            
        except Exception as e:
            logger.error(f"发送每日摘要邮件失败: {e}")
            return False
    
    def send_welcome_email(self, to_email: str, user_name: str) -> bool:
        """发送欢迎邮件"""
        try:
            subject = "欢迎使用 TechTrend AI - 智能科技热点推送工具"
            
            html_content = self._generate_welcome_html(user_name)
            text_content = f"""
亲爱的{user_name}，

欢迎使用 TechTrend AI！

我们是一款基于AI技术的智能科技资讯聚合与个性化推送工具，将为您提供：

✅ 智能数据采集 - 自动抓取国内外主流科技网站热点资讯
✅ AI内容分析 - 利用大语言模型分析筛选热点内容  
✅ 个性化推荐 - 基于您的偏好推荐最相关的科技内容
✅ 选题生成 - 自动生成多角度选题建议和内容大纲
✅ 灵活推送 - 支持邮件和短信多种推送方式

请访问我们的平台完成您的个性化设置，开始享受智能化的科技资讯服务。

祝您使用愉快！

TechTrend AI 团队
"""
            
            return self._send_simple_email(to_email, subject, text_content, html_content)
            
        except Exception as e:
            logger.error(f"发送欢迎邮件失败: {e}")
            return False
    
    def send_emergency_alert(self, to_email: str, user_name: str, alert_content: str) -> bool:
        """发送紧急科技新闻警报"""
        try:
            subject = "🚨 重要科技新闻提醒 - TechTrend AI"
            
            html_content = f"""
<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <style>
        body {{ font-family: Arial, sans-serif; }}
        .alert {{ background: #ff4444; color: white; padding: 15px; border-radius: 5px; }}
        .content {{ padding: 20px; }}
    </style>
</head>
<body>
    <div class="alert">
        <h2>🚨 重要科技新闻提醒</h2>
    </div>
    <div class="content">
        <p>亲爱的{user_name}，</p>
        <p>我们发现了一条重要的科技新闻，特别为您推送：</p>
        <div style="background: #f5f5f5; padding: 15px; border-radius: 5px; margin: 15px 0;">
            {alert_content}
        </div>
        <p>请及时关注相关动态。</p>
        <p>TechTrend AI 团队</p>
    </div>
</body>
</html>
"""
            
            text_content = f"""
🚨 重要科技新闻提醒

亲爱的{user_name}，

我们发现了一条重要的科技新闻，特别为您推送：

{alert_content}

请及时关注相关动态。

TechTrend AI 团队
"""
            
            return self._send_simple_email(to_email, subject, text_content, html_content)
            
        except Exception as e:
            logger.error(f"发送紧急警报邮件失败: {e}")
            return False
    
    def _generate_daily_digest_html(self, user_name: str, content: Dict[str, Any]) -> str:
        """生成每日摘要HTML内容"""
        articles = content.get('articles', [])
        topics = content.get('topics', [])
        user_interests = content.get('user_interests', [])
        
        html = f"""
<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{content.get('subject', 'TechTrend AI 每日推送')}</title>
    <style>
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            line-height: 1.6;
            color: #333;
            max-width: 800px;
            margin: 0 auto;
            padding: 20px;
            background-color: #f8f9fa;
        }}
        .container {{
            background: white;
            border-radius: 8px;
            overflow: hidden;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }}
        .header {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 30px;
            text-align: center;
        }}
        .header h1 {{
            margin: 0;
            font-size: 28px;
        }}
        .header p {{
            margin: 10px 0 0 0;
            opacity: 0.9;
        }}
        .content {{
            padding: 30px;
        }}
        .greeting {{
            font-size: 18px;
            margin-bottom: 25px;
            color: #2c3e50;
        }}
        .interests {{
            background: #e8f4fd;
            padding: 15px;
            border-radius: 6px;
            margin-bottom: 25px;
            border-left: 4px solid #3498db;
        }}
        .section {{
            margin-bottom: 35px;
        }}
        .section h2 {{
            color: #2c3e50;
            font-size: 22px;
            margin-bottom: 20px;
            padding-bottom: 10px;
            border-bottom: 2px solid #eee;
        }}
        .article {{
            border: 1px solid #e1e8ed;
            border-radius: 6px;
            padding: 20px;
            margin-bottom: 15px;
            background: #fafbfc;
        }}
        .article h3 {{
            margin: 0 0 10px 0;
            color: #1a73e8;
            font-size: 18px;
        }}
        .article h3 a {{
            color: #1a73e8;
            text-decoration: none;
        }}
        .article h3 a:hover {{
            text-decoration: underline;
        }}
        .article-meta {{
            color: #657786;
            font-size: 14px;
            margin-bottom: 10px;
        }}
        .article-summary {{
            color: #14171a;
            margin-bottom: 10px;
        }}
        .tags {{
            margin-top: 10px;
        }}
        .tag {{
            display: inline-block;
            background: #e3f2fd;
            color: #1976d2;
            padding: 4px 8px;
            border-radius: 12px;
            font-size: 12px;
            margin-right: 5px;
            margin-bottom: 5px;
        }}
        .reasons {{
            background: #e8f5e8;
            color: #2e7d32;
            padding: 8px 12px;
            border-radius: 4px;
            font-size: 13px;
            margin-top: 8px;
        }}
        .topic {{
            background: white;
            border: 1px solid #e1e8ed;
            border-radius: 6px;
            padding: 15px;
            margin-bottom: 12px;
        }}
        .topic h4 {{
            margin: 0 0 8px 0;
            color: #1a73e8;
            font-size: 16px;
        }}
        .topic-meta {{
            color: #657786;
            font-size: 13px;
            margin-bottom: 8px;
        }}
        .footer {{
            background: #f8f9fa;
            padding: 20px 30px;
            text-align: center;
            color: #657786;
            font-size: 14px;
            border-top: 1px solid #eee;
        }}
        .footer a {{
            color: #1a73e8;
            text-decoration: none;
        }}
        @media (max-width: 600px) {{
            body {{ padding: 10px; }}
            .content {{ padding: 20px; }}
            .header {{ padding: 20px; }}
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🚀 TechTrend AI</h1>
            <p>{content.get('subject', 'TechTrend AI 每日推送')}</p>
        </div>
        
        <div class="content">
            <div class="greeting">
                亲爱的{user_name}，早上好！👋
            </div>
            
            {f'''
            <div class="interests">
                <strong>📌 您关注的领域：</strong> {" • ".join(user_interests)}
            </div>
            ''' if user_interests else ''}
            
            <div class="section">
                <h2>📰 今日热点文章 ({len(articles)}条)</h2>
"""
        
        # 添加文章
        for i, article in enumerate(articles[:15], 1):
            reasons_html = ""
            if article.get('reasons'):
                reasons_html = f'<div class="reasons">💡 推荐理由: {" • ".join(article["reasons"][:3])}</div>'
            
            tags_html = ""
            if article.get('tags'):
                tags_html = '<div class="tags">' + ''.join([
                    f'<span class="tag">{tag}</span>' for tag in article['tags'][:5]
                ]) + '</div>'
            
            html += f"""
                <div class="article">
                    <h3><a href="{article.get('url', '#')}" target="_blank">{article.get('title', '未知标题')}</a></h3>
                    <div class="article-meta">
                        📰 {article.get('source_name', '未知来源')} | 
                        🎯 AI评分: {article.get('ai_score', 0):.1f} | 
                        🔥 热度: {article.get('heat_score', 0):.1f}
                    </div>
                    {f'<div class="article-summary">{article.get("summary", "")[:200]}...</div>' if article.get('summary') else ''}
                    {reasons_html}
                    {tags_html}
                </div>
"""
        
        # 添加选题建议
        if topics:
            html += f"""
            </div>
            
            <div class="section">
                <h2>💡 精选选题建议 ({len(topics)}个)</h2>
"""
            for topic in topics[:5]:
                html += f"""
                <div class="topic">
                    <h4>{topic.get('title', '未知选题')}</h4>
                    <div class="topic-meta">
                        📍 角度: {topic.get('angle', '')} | 
                        👥 目标受众: {topic.get('target_audience', '')} | 
                        🔥 热度预测: {topic.get('heat_prediction', 5)}/10
                    </div>
                    {f'<div style="color: #657786; font-size: 13px;">{topic.get("outline", "")[:150]}...</div>' if topic.get('outline') else ''}
                </div>
"""
        
        html += """
            </div>
        </div>
        
        <div class="footer">
            <p>感谢使用 TechTrend AI 智能科技热点推送服务</p>
            <p>如需取消推送或修改设置，请访问 <a href="#">个人设置页面</a></p>
        </div>
    </div>
</body>
</html>
"""
        
        return html
    
    def _generate_welcome_html(self, user_name: str) -> str:
        """生成欢迎邮件HTML内容"""
        return f"""
<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <style>
        body {{
            font-family: Arial, sans-serif;
            line-height: 1.6;
            color: #333;
            max-width: 600px;
            margin: 0 auto;
            padding: 20px;
        }}
        .header {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 30px;
            text-align: center;
            border-radius: 8px 8px 0 0;
        }}
        .content {{
            background: white;
            padding: 30px;
            border: 1px solid #ddd;
            border-radius: 0 0 8px 8px;
        }}
        .feature {{
            background: #f8f9fa;
            padding: 15px;
            margin: 10px 0;
            border-left: 4px solid #667eea;
        }}
        .cta {{
            background: #667eea;
            color: white;
            padding: 15px 30px;
            text-decoration: none;
            border-radius: 5px;
            display: inline-block;
            margin: 20px 0;
        }}
    </style>
</head>
<body>
    <div class="header">
        <h1>🚀 欢迎使用 TechTrend AI</h1>
        <p>智能科技热点推送工具</p>
    </div>
    <div class="content">
        <p>亲爱的{user_name}，</p>
        
        <p>欢迎加入 TechTrend AI 社区！我们很高兴为您提供最智能的科技资讯服务。</p>
        
        <h3>🎯 为您提供的核心功能：</h3>
        
        <div class="feature">
            <strong>🤖 智能数据采集</strong><br>
            自动抓取国内外主流科技网站的热点资讯，为您节省搜索时间
        </div>
        
        <div class="feature">
            <strong>🧠 AI内容分析</strong><br>
            利用大语言模型分析筛选热点内容，确保推送质量
        </div>
        
        <div class="feature">
            <strong>🎯 个性化推荐</strong><br>
            基于您的偏好和历史行为，推荐最相关的科技内容
        </div>
        
        <div class="feature">
            <strong>✨ 选题生成</strong><br>
            自动生成多角度选题建议和内容大纲，助力您的创作
        </div>
        
        <div class="feature">
            <strong>📧 灵活推送</strong><br>
            支持邮件和短信多种推送方式，随时随地获取信息
        </div>
        
        <p>现在就开始设置您的偏好，享受个性化的科技资讯服务吧！</p>
        
        <a href="#" class="cta">完成个性化设置</a>
        
        <p>如果您有任何问题，随时可以联系我们的客服团队。</p>
        
        <p>祝您使用愉快！</p>
        
        <p>TechTrend AI 团队</p>
    </div>
</body>
</html>
"""
    
    def _send_simple_email(self, to_email: str, subject: str, 
                          text_content: str, html_content: str = None) -> bool:
        """发送简单邮件"""
        try:
            if html_content:
                msg = MIMEMultipart('alternative')
                part1 = MIMEText(text_content, 'plain', 'utf-8')
                part2 = MIMEText(html_content, 'html', 'utf-8')
                msg.attach(part1)
                msg.attach(part2)
            else:
                msg = MIMEText(text_content, 'plain', 'utf-8')
            
            msg['Subject'] = subject
            msg['From'] = self.from_email
            msg['To'] = to_email
            
            return self._send_email(msg)
            
        except Exception as e:
            logger.error(f"发送邮件失败: {e}")
            return False
    
    def _send_email(self, msg) -> bool:
        """发送邮件的底层方法"""
        if not all([self.smtp_host, self.smtp_user, self.smtp_password]):
            logger.error("邮件服务配置不完整")
            return False
        
        try:
            # 创建SMTP连接
            if self.smtp_port == 465:
                server = smtplib.SMTP_SSL(self.smtp_host, self.smtp_port)
            else:
                server = smtplib.SMTP(self.smtp_host, self.smtp_port)
                server.starttls()
            
            # 登录并发送
            server.login(self.smtp_user, self.smtp_password)
            text = msg.as_string()
            server.sendmail(self.from_email, msg['To'], text)
            server.quit()
            
            logger.info(f"邮件发送成功: {msg['To']}")
            return True
            
        except Exception as e:
            logger.error(f"SMTP发送失败: {e}")
            return False
