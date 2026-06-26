import logging
import time
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

logger = logging.getLogger(__name__)


class ConcertFinder:
    """演唱会搜索与监控"""

    def __init__(self, driver, wait):
        """
        初始化搜索器
        
        Args:
            driver: Selenium WebDriver
            wait: WebDriverWait 对象
        """
        self.driver = driver
        self.wait = wait

    def search_concert(self, singer: str, city: str = "") -> list:
        """
        搜索演唱会
        
        Args:
            singer: 歌手名
            city: 城市（可选）
            
        Returns:
            演唱会信息列表
        """
        try:
            logger.info(f"搜索演唱会: {singer} {city}")
            
            # 进入大麦网首页
            self.driver.get("https://www.damai.cn/")
            time.sleep(2)
            
            # 在搜索框输入歌手名
            search_box = self.wait.until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "input.search-txt"))
            )
            search_box.clear()
            search_box.send_keys(singer)
            
            # 点击搜索
            search_btn = self.driver.find_element(By.CSS_SELECTOR, "button.search-btn")
            search_btn.click()
            
            time.sleep(3)
            
            # 解析结果
            concerts = self._parse_search_results(city)
            logger.info(f"找到 {len(concerts)} 场演唱会")
            return concerts
            
        except Exception as e:
            logger.error(f"搜索失败: {e}")
            return []

    def _parse_search_results(self, city: str = "") -> list:
        """解析搜索结果"""
        concerts = []
        try:
            items = self.driver.find_elements(By.CSS_SELECTOR, "li.list-item")
            
            for item in items:
                try:
                    title = item.find_element(By.CSS_SELECTOR, "h3.title").text
                    venue = item.find_element(By.CSS_SELECTOR, ".venue").text
                    date = item.find_element(By.CSS_SELECTOR, ".date").text
                    
                    # 如果指定了城市，则过滤
                    if city and city not in venue:
                        continue
                    
                    concert_url = item.find_element(By.CSS_SELECTOR, "a").get_attribute("href")
                    
                    concerts.append({
                        'title': title,
                        'venue': venue,
                        'date': date,
                        'url': concert_url
                    })
                except:
                    continue
                    
            return concerts
        except Exception as e:
            logger.error(f"解析结果失败: {e}")
            return []

    def get_performance_details(self, concert_url: str, target_date: str = "") -> dict:
        """
        获取演唱会详情（包括场次、票价等）
        
        Args:
            concert_url: 演唱会页面URL
            target_date: 目标日期（如无则返回所有）
            
        Returns:
            演唱会详情字典
        """
        try:
            logger.info(f"获取演唱会详情: {concert_url}")
            self.driver.get(concert_url)
            time.sleep(2)
            
            details = {
                'shows': [],
                'prices': []
            }
            
            # 获取场次信息
            show_items = self.driver.find_elements(By.CSS_SELECTOR, ".select-date li")
            for show in show_items:
                try:
                    show_date = show.find_element(By.CSS_SELECTOR, ".date").text
                    if target_date and target_date not in show_date:
                        continue
                    
                    show_text = show.text
                    details['shows'].append({
                        'date': show_date,
                        'info': show_text
                    })
                except:
                    continue
            
            # 获取票价信息
            price_items = self.driver.find_elements(By.CSS_SELECTOR, ".price-item")
            for price in price_items:
                try:
                    price_text = price.text
                    details['prices'].append(price_text)
                except:
                    continue
            
            logger.info(f"获取到 {len(details['shows'])} 场演出, {len(details['prices'])} 种票价")
            return details
            
        except Exception as e:
            logger.error(f"获取详情失败: {e}")
            return {'shows': [], 'prices': []}

    def monitor_ticket_release(self, concert_url: str, check_interval: int = 60) -> bool:
        """
        监控开售状态
        
        Args:
            concert_url: 演唱会URL
            check_interval: 检查间隔（秒）
            
        Returns:
            是否开售
        """
        logger.info(f"开始监控: {concert_url}")
        
        while True:
            try:
                self.driver.get(concert_url)
                time.sleep(1)
                
                # 检查是否有"立即购票"按钮
                buy_btns = self.driver.find_elements(By.XPATH, "//a[contains(text(), '立即购票')]")
                
                if buy_btns:
                    logger.info("✓ 演唱会已开售！")
                    return True
                
                logger.debug(f"未开售，{check_interval}秒后重新检查...")
                time.sleep(check_interval)
                
            except Exception as e:
                logger.error(f"监控出错: {e}")
                time.sleep(check_interval)
