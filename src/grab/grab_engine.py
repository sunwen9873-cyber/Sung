import logging
import time
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from config.settings import GRAB_RETRY_COUNT, GRAB_TIMEOUT

logger = logging.getLogger(__name__)


class GrabEngine:
    """抢票核心引擎"""

    def __init__(self, driver, wait, config: dict):
        """
        初始化抢票引擎
        
        Args:
            driver: Selenium WebDriver
            wait: WebDriverWait 对象
            config: 配置字典
        """
        self.driver = driver
        self.wait = wait
        self.config = config
        self.retry_count = 0

    def grab_ticket(self, concert_url: str, target_date: str, price_level: str) -> bool:
        """
        执行抢票流程
        
        Args:
            concert_url: 演唱会URL
            target_date: 目标日期
            price_level: 票价等级
            
        Returns:
            是否成功进入支付
        """
        try:
            logger.info(f"开始抢票: {target_date} {price_level}")
            
            # 第1步：进入演唱会页面
            self.driver.get(concert_url)
            time.sleep(1)
            
            # 第2步：选择场次
            if not self._select_show(target_date):
                logger.error("选择场次失败")
                return False
            
            time.sleep(0.5)
            
            # 第3步：选择票价
            if not self._select_price(price_level):
                logger.error("选择票价失败")
                return False
            
            time.sleep(0.5)
            
            # 第4步：点击"立即购票"或"确认无误，前往支付"
            if not self._click_buy_button():
                logger.error("点击购票失败")
                return False
            
            logger.info("✓ 成功进入支付流程")
            return True
            
        except Exception as e:
            logger.error(f"抢票异常: {e}")
            return False

    def _select_show(self, target_date: str) -> bool:
        """选择场次"""
        try:
            logger.debug(f"选择场次: {target_date}")
            
            # 查找包含目标日期的场次选项
            show_options = self.driver.find_elements(By.CSS_SELECTOR, ".select-date li")
            
            for option in show_options:
                if target_date in option.text:
                    option.click()
                    time.sleep(0.3)
                    logger.debug("✓ 场次选择成功")
                    return True
            
            logger.warning(f"未找到场次: {target_date}")
            return False
            
        except Exception as e:
            logger.error(f"选择场次失败: {e}")
            return False

    def _select_price(self, price_level: str) -> bool:
        """选择票价"""
        try:
            logger.debug(f"选择票价: {price_level}")
            
            # 查找票价选项
            price_items = self.driver.find_elements(By.CSS_SELECTOR, ".price-item")
            
            for item in price_items:
                item_text = item.text
                # 匹配票价等级或价格范围
                if price_level in item_text or self._match_price_level(item_text, price_level):
                    item.click()
                    time.sleep(0.3)
                    logger.debug("✓ 票价选择成功")
                    return True
            
            # 如果没有找到，选择第一个可用的
            if price_items:
                price_items[0].click()
                logger.warning("未找到指定票价，使用第一个")
                return True
            
            return False
            
        except Exception as e:
            logger.error(f"选择票价失败: {e}")
            return False

    @staticmethod
    def _match_price_level(item_text: str, price_level: str) -> bool:
        """匹配票价等级"""
        # 可根据需要扩展匹配逻辑
        level_map = {
            '便宜': ['100', '150', '200'],
            '中票': ['300', '400', '500'],
            '贵': ['600', '800', '1000']
        }
        
        if price_level in level_map:
            return any(price in item_text for price in level_map[price_level])
        
        return price_level in item_text

    def _click_buy_button(self) -> bool:
        """点击购票按钮"""
        try:
            # 尝试多种按钮文案
            button_texts = [
                "立即购票",
                "确认无误，前往支付",
                "前往支付",
                "结算"
            ]
            
            for text in button_texts:
                try:
                    btn = self.driver.find_element(
                        By.XPATH, 
                        f"//button[contains(text(), '{text}')] | //a[contains(text(), '{text}')]"
                    )
                    btn.click()
                    time.sleep(1)
                    logger.debug(f"✓ 点击按钮成功: {text}")
                    return True
                except:
                    continue
            
            logger.warning("未找到购票按钮")
            return False
            
        except Exception as e:
            logger.error(f"点击购票按钮失败: {e}")
            return False

    def retry_grab(self, concert_url: str, target_date: str, price_level: str, max_retries: int = None) -> bool:
        """重试抢票"""
        if max_retries is None:
            max_retries = GRAB_RETRY_COUNT
        
        for attempt in range(max_retries):
            logger.info(f"抢票尝试 {attempt + 1}/{max_retries}")
            if self.grab_ticket(concert_url, target_date, price_level):
                return True
            time.sleep(1)
        
        logger.error(f"抢票失败，已重试 {max_retries} 次")
        return False
