import logging
import time
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC

logger = logging.getLogger(__name__)


class AliPayHandler:
    """支付宝支付处理"""

    def __init__(self, driver, wait):
        self.driver = driver
        self.wait = wait

    def select_alipay(self) -> bool:
        """
        选择支付宝支付方式
        """
        try:
            logger.info("选择支付宝支付...")
            
            # 查找支付宝支付选项
            alipay_options = self.driver.find_elements(
                By.XPATH, 
                "//input[@value='alipay'] | //label[contains(text(), '支付宝')]"
            )
            
            if alipay_options:
                alipay_options[0].click()
                time.sleep(0.5)
                logger.info("✓ 支付宝已选择")
                return True
            
            logger.warning("未找到支付宝支付选项")
            return False
            
        except Exception as e:
            logger.error(f"选择支付宝失败: {e}")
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

    def wait_for_payment_complete(self, timeout: int = 300) -> bool:
        """
        等待支付宝支付完成
        
        Args:
            timeout: 超时时间（秒）
        """
        try:
            logger.info("等待支付宝支付完成...")
            
            # 等待成功页面
            self.wait.until(
                EC.presence_of_element_located(
                    (By.XPATH, "//text()[contains(., '支付成功')] | //div[contains(text(), '订单已生成')]"),
                ),
                timeout=timeout
            )
            
            logger.info("✓ 支付宝支付完成")
            return True
            
        except Exception as e:
            logger.error(f"支付等待失败或超时: {e}")
            return False

    def auto_pay(self) -> bool:
        """
        自动完成支付宝支付流程
        """
        try:
            # 选择支付方式
            if not self.select_alipay():
                return False
            
            # 点击支付
            if not self.click_pay_button():
                return False
            
            # 等待支付完成
            if self.wait_for_payment_complete():
                logger.info("✓ 支付宝支付流程完成")
                return True
            
            return False
            
        except Exception as e:
            logger.error(f"支付宝支付流程失败: {e}")
            return False
