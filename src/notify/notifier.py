import logging
import smtplib
import requests
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

logger = logging.getLogger(__name__)


class Notifier:
    """通知器 - 支持邮件、钉钉、企业微信"""

    def __init__(self, config: dict):
        """
        初始化通知器
        
        Args:
            config: 通知配置字典
        """
        self.config = config
        self.enabled = config.get('enabled', True)
        self.method = config.get('method', 'email')

    def send_success_notification(self, ticket_info: dict) -> bool:
        """
        发送抢票成功通知
        
        Args:
            ticket_info: 票务信息字典
            
        Returns:
            是否发送成功
        """
        if not self.enabled:
            return True
        
        message = self._format_message(ticket_info)
        
        if self.method == 'email':
            return self._send_email("🎉 抢票成功！", message)
        elif self.method == 'dingtalk':
            return self._send_dingtalk(message)
        elif self.method == 'wechat':
            return self._send_wechat(message)
        
        return False

    def send_failure_notification(self, error_msg: str) -> bool:
        """
        发送抢票失败通知
        
        Args:
            error_msg: 错误信息
            
        Returns:
            是否发送成功
        """
        if not self.enabled:
            return True
        
        message = f"❌ 抢票失败\n\n错误信息: {error_msg}"
        
        if self.method == 'email':
            return self._send_email("抢票失败通知", message)
        elif self.method == 'dingtalk':
            return self._send_dingtalk(message)
        elif self.method == 'wechat':
            return self._send_wechat(message)
        
        return False

    @staticmethod
    def _format_message(ticket_info: dict) -> str:
        """
        格式化消息
        """
        message = f"""🎉 恭喜！抢票成功

演唱会: {ticket_info.get('concert', 'N/A')}
日期: {ticket_info.get('date', 'N/A')}
场次: {ticket_info.get('show', 'N/A')}
票价: {ticket_info.get('price', 'N/A')}
张数: {ticket_info.get('quantity', 'N/A')}
订单号: {ticket_info.get('order_id', 'N/A')}

请登录大麦网查看订单详情或继续支付
"""
        return message

    def _send_email(self, subject: str, message: str) -> bool:
        """
        发送邮件
        """
        try:
            email_config = self.config.get('email', {})
            
            msg = MIMEMultipart()
            msg['From'] = email_config['sender']
            msg['To'] = email_config['receiver']
            msg['Subject'] = subject
            
            msg.attach(MIMEText(message, 'plain', 'utf-8'))
            
            with smtplib.SMTP(email_config['smtp_server'], email_config['smtp_port']) as server:
                server.starttls()
                server.login(email_config['sender'], email_config['password'])
                server.send_message(msg)
            
            logger.info(f"✓ 邮件已发送: {email_config['receiver']}")
            return True
            
        except Exception as e:
            logger.error(f"邮件发送失败: {e}")
            return False

    def _send_dingtalk(self, message: str) -> bool:
        """
        发送钉钉通知
        """
        try:
            webhook = self.config.get('dingtalk', {}).get('webhook')
            
            payload = {
                'msgtype': 'text',
                'text': {'content': message}
            }
            
            response = requests.post(webhook, json=payload, timeout=10)
            
            if response.status_code == 200:
                logger.info("✓ 钉钉通知已发送")
                return True
            else:
                logger.error(f"钉钉通知失败: {response.text}")
                return False
                
        except Exception as e:
            logger.error(f"钉钉通知发送失败: {e}")
            return False

    def _send_wechat(self, message: str) -> bool:
        """
        发送企业微信通知
        """
        try:
            webhook = self.config.get('wechat', {}).get('webhook')
            
            payload = {
                'msgtype': 'text',
                'text': {'content': message}
            }
            
            response = requests.post(webhook, json=payload, timeout=10)
            
            if response.status_code == 200:
                logger.info("✓ 企业微信通知已发送")
                return True
            else:
                logger.error(f"企业微信通知失败: {response.text}")
                return False
                
        except Exception as e:
            logger.error(f"企业微信通知发送失败: {e}")
            return False
