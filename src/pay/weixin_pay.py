import logging
import time
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC

logger = logging.getLogger(__name__)


class WeixinPayHandler:
    """微信支付处理"""

    def __init__(self, driver, wait):
        self.driver = driver
        self.wait = wait

    def select_weixin_pay(self) -> bool:
        """
        选择微信支付方式
        """
        try:
            logger.info("选择微信支付...")
            
            # 查找微信支付选项
            weixin_options = self.driver.find_elements(
                By.XPATH, 
                "//input[@value='weixin'] | //label[contains(text(), '微信')]"
            )
            
            if weixin_options:
                weixin_options[0].click()
                time.sleep(0.5)
                logger.info("✓ 微信支付已选择")
                return True
            
            logger.warning("未找到微信支付选项")
            return False
            
        except Exception as e:
            logger.error(f"选择微信支付失败: {e}")
            return False

    def click_pay_button(self) -> bool:
        """
        点击支付按钮
        """
        try:
            logger.info("点击支付按钮...")
            
            # 查找支付按钮
            pay_btn = self.driver.find_element(
                By.XPATH, 
                "//button[contains(text(), '支付')] | //button[contains(text(), '完成支付')]"
            )
            pay_btn.click()
            time.sleep(2)
            
            logger.info("✓ 支付按钮已点击")
            return True
            
        except Exception as e:
            logger.error(f"点击支付按钮失败: {e}")
            return False

    def wait_for_qrcode(self, timeout: int = 300) -> bool:
        """
        等待支付二维码，用户需手动扫描
        
        Args:
            timeout: 超时时间（秒）
        """
        try:
            logger.info("等待微信支付二维码...")
            logger.info("请使用微信扫描二维码完成支付")
            
            # 等待支付完成（检查是否有成功提示）
            success_text = self.wait.until(
                EC.presence_of_element_located(
                    (By.XPATH, "//text()[contains(., '支付成功')] | //div[contains(text(), '订单已生成')]"),
                ),
                timeout=timeout
            )
            
            logger.info("✓ 支付成功")
            return True
            
        except Exception as e:
            logger.error(f"支付等待失败或超时: {e}")
            return False

    def auto_pay(self) -> bool:
        """
        自动完成微信支付流程（需要用户手动扫二维码）
        """
        try:
            # 选择支付方式
            if not self.select_weixin_pay():
                return False
            
            # 点击支付
            if not self.click_pay_button():
                return False
            
            # 等待二维码扫描完成
            if self.wait_for_qrcode():
                logger.info("✓ 微信支付流程完成")
                return True
            
            return False
            
        except Exception as e:
            logger.error(f"微信支付流程失败: {e}")
            return False
