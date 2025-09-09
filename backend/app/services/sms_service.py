"""
短信服务
"""
import json
import logging
from typing import Optional

try:
    from alibabacloud_dysmsapi20170525.client import Client as DysmsapiClient
    from alibabacloud_tea_openapi import models as open_api_models
    from alibabacloud_dysmsapi20170525 import models as dysmsapi_models
    from alibabacloud_tea_util import models as util_models
    ALIYUN_SDK_AVAILABLE = True
except ImportError:
    ALIYUN_SDK_AVAILABLE = False
    logger = logging.getLogger(__name__)
    logger.warning("阿里云短信SDK未安装，短信功能将不可用")

from ..core.config import settings

logger = logging.getLogger(__name__)


class SMSService:
    """短信服务类"""
    
    def __init__(self):
        self.access_key_id = settings.ALIYUN_ACCESS_KEY_ID
        self.access_key_secret = settings.ALIYUN_ACCESS_KEY_SECRET
        self.sign_name = settings.SMS_SIGN_NAME
        self.client = None
        
        if ALIYUN_SDK_AVAILABLE and all([self.access_key_id, self.access_key_secret]):
            self._init_client()
    
    def _init_client(self):
        """初始化阿里云短信客户端"""
        try:
            config = open_api_models.Config(
                access_key_id=self.access_key_id,
                access_key_secret=self.access_key_secret
            )
            config.endpoint = 'dysmsapi.aliyuncs.com'
            self.client = DysmsapiClient(config)
            
        except Exception as e:
            logger.error(f"初始化短信客户端失败: {e}")
    
    def send_daily_digest(self, phone: str, content: str) -> bool:
        """发送每日摘要短信"""
        if not self._is_available():
            return False
        
        try:
            # 简化内容以适应短信长度限制
            simplified_content = self._simplify_content(content)
            
            # 使用验证码模板（这里需要根据实际的阿里云短信模板调整）
            template_code = "SMS_123456789"  # 需要替换为实际的模板CODE
            template_params = {
                "content": simplified_content
            }
            
            return self._send_sms(phone, template_code, template_params)
            
        except Exception as e:
            logger.error(f"发送每日摘要短信失败: {e}")
            return False
    
    def send_verification_code(self, phone: str, code: str) -> bool:
        """发送验证码短信"""
        if not self._is_available():
            return False
        
        try:
            # 验证码模板
            template_code = "SMS_123456788"  # 需要替换为实际的验证码模板CODE
            template_params = {
                "code": code
            }
            
            return self._send_sms(phone, template_code, template_params)
            
        except Exception as e:
            logger.error(f"发送验证码短信失败: {e}")
            return False
    
    def send_welcome_sms(self, phone: str, user_name: str) -> bool:
        """发送欢迎短信"""
        if not self._is_available():
            return False
        
        try:
            template_code = "SMS_123456787"  # 需要替换为实际的欢迎短信模板CODE
            template_params = {
                "name": user_name
            }
            
            return self._send_sms(phone, template_code, template_params)
            
        except Exception as e:
            logger.error(f"发送欢迎短信失败: {e}")
            return False
    
    def send_emergency_alert(self, phone: str, alert_content: str) -> bool:
        """发送紧急提醒短信"""
        if not self._is_available():
            return False
        
        try:
            # 紧急提醒模板
            template_code = "SMS_123456786"  # 需要替换为实际的紧急提醒模板CODE
            simplified_alert = alert_content[:100]  # 限制长度
            
            template_params = {
                "alert": simplified_alert
            }
            
            return self._send_sms(phone, template_code, template_params)
            
        except Exception as e:
            logger.error(f"发送紧急提醒短信失败: {e}")
            return False
    
    def _send_sms(self, phone: str, template_code: str, template_params: dict) -> bool:
        """发送短信的底层方法"""
        if not self.client:
            logger.error("短信客户端未初始化")
            return False
        
        try:
            request = dysmsapi_models.SendSmsRequest(
                phone_numbers=phone,
                sign_name=self.sign_name,
                template_code=template_code,
                template_param=json.dumps(template_params, ensure_ascii=False)
            )
            
            runtime = util_models.RuntimeOptions()
            response = self.client.send_sms_with_options(request, runtime)
            
            if response.body.code == 'OK':
                logger.info(f"短信发送成功: {phone}")
                return True
            else:
                logger.error(f"短信发送失败: {response.body.code} - {response.body.message}")
                return False
                
        except Exception as e:
            logger.error(f"调用短信API失败: {e}")
            return False
    
    def _simplify_content(self, content: str) -> str:
        """简化短信内容"""
        # 短信内容需要简化，因为有长度限制
        if len(content) <= 60:
            return content
        
        # 简单截断并添加省略号
        return content[:57] + "..."
    
    def _is_available(self) -> bool:
        """检查短信服务是否可用"""
        if not ALIYUN_SDK_AVAILABLE:
            logger.warning("阿里云短信SDK未安装")
            return False
        
        if not all([self.access_key_id, self.access_key_secret, self.sign_name]):
            logger.warning("短信服务配置不完整")
            return False
        
        if not self.client:
            logger.warning("短信客户端未初始化")
            return False
        
        return True
    
    def validate_phone(self, phone: str) -> bool:
        """验证手机号格式"""
        import re
        
        # 简单的中国手机号验证
        pattern = r'^1[3-9]\d{9}$'
        return bool(re.match(pattern, phone))
    
    def get_sms_quota(self) -> Optional[dict]:
        """获取短信配额信息（如果API支持）"""
        # 这里可以实现获取短信配额的逻辑
        # 阿里云短信服务可能需要单独的API调用
        return None


# 模拟短信服务（用于开发和测试环境）
class MockSMSService(SMSService):
    """模拟短信服务（用于测试）"""
    
    def __init__(self):
        super().__init__()
        self.sent_messages = []  # 存储发送的短信记录
    
    def _send_sms(self, phone: str, template_code: str, template_params: dict) -> bool:
        """模拟发送短信"""
        message = {
            'phone': phone,
            'template_code': template_code,
            'template_params': template_params,
            'sent_at': logger.info(f"[模拟短信] 发送到 {phone}: 模板{template_code}, 参数{template_params}")
            return True
        }
        
        self.sent_messages.append(message)
        logger.info(f"[模拟短信] 发送到 {phone}: 模板{template_code}, 参数{template_params}")
        return True
    
    def _is_available(self) -> bool:
        """模拟服务总是可用"""
        return True
    
    def get_sent_messages(self) -> list:
        """获取已发送的短信记录"""
        return self.sent_messages
    
    def clear_sent_messages(self):
        """清空发送记录"""
        self.sent_messages = []


# 根据环境选择服务实例
def get_sms_service() -> SMSService:
    """获取短信服务实例"""
    if settings.DEBUG:
        return MockSMSService()
    else:
        return SMSService()
