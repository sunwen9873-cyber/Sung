import logging
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from config.settings import DEFAULT_TIMEOUT, DATEI_URL

logger = logging.getLogger(__name__)


class LoginBase:
    """大麦网登录基类"""

    def __init__(self, config: dict):
        """
        初始化登录器
        
        Args:
            config: 配置字典，包含 login_method, phone, password 等
        """
        self.config = config
        self.driver = None
        self.wait = None

    def init_driver(self, headless=False, proxy=None):
        """初始化浏览器驱动"""
        options = webdriver.ChromeOptions()
        
        if headless:
            options.add_argument('--headless')
        
        # 隐藏 selenium 标记（反爬虫）
        options.add_experimental_option('excludeSwitches', ['enable-automation'])
        options.add_experimental_option('useAutomationExtension', False)
        options.add_argument('user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36')
        
        if proxy:
            options.add_argument(f'--proxy-server={proxy}')
        
        try:
            self.driver = webdriver.Chrome(options=options)
            self.wait = WebDriverWait(self.driver, DEFAULT_TIMEOUT)
            logger.info("浏览器驱动初始化成功")
        except Exception as e:
            logger.error(f"浏览器驱动初始化失败: {e}")
            raise

    def login_with_qrcode(self):
        """二维码扫描登录"""
        logger.info("开始二维码登录...")
        try:
            self.driver.get(DATEI_URL)
            
            # 等待页面加载
            time.sleep(2)
            
            # 点击登录按钮
            login_btn = self.wait.until(
                EC.presence_of_element_located((By.XPATH, "//button[contains(text(), '登录')]"))
            )
            login_btn.click()
            
            logger.info("已打开登录窗口，请扫描二维码进行登录...")
            
            # 等待登录成功（检测是否跳转）
            time.sleep(20)  # 给用户充足的扫码时间
            
            # 检查是否登录成功
            if "user" in self.driver.current_url or "account" in self.driver.current_url:
                logger.info("✓ 二维码登录成功")
                return True
            else:
                logger.warning("登录可能未成功，请检查")
                return False
                
        except Exception as e:
            logger.error(f"二维码登录失败: {e}")
            return False

    def login_with_phone(self, phone: str, password: str):
        """手机号登录"""
        logger.info(f"开始手机号登录: {phone}")
        try:
            self.driver.get(DATEI_URL)
            time.sleep(2)
            
            # 点击登录
            login_btn = self.wait.until(
                EC.presence_of_element_located((By.XPATH, "//button[contains(text(), '登录')]"))
            )
            login_btn.click()
            
            # 填入手机号
            phone_input = self.wait.until(
                EC.presence_of_element_located((By.XPATH, "//input[@placeholder='请输入手机号']"))
            )
            phone_input.send_keys(phone)
            
            # 填入密码
            pwd_input = self.driver.find_element(By.XPATH, "//input[@type='password']")
            pwd_input.send_keys(password)
            
            # 点击登录按钮
            submit_btn = self.driver.find_element(By.XPATH, "//button[contains(text(), '登录')]")
            submit_btn.click()
            
            # 等待登录完成
            time.sleep(5)
            logger.info("✓ 手机号登录成功")
            return True
            
        except Exception as e:
            logger.error(f"手机号登录失败: {e}")
            return False

    def is_logged_in(self) -> bool:
        """检查是否已登录"""
        try:
            # 尝试访问个人中心或其他需要登录的页面
            self.driver.get("https://account.damai.cn/")
            time.sleep(2)
            return "login" not in self.driver.current_url
        except:
            return False

    def quit(self):
        """关闭浏览器"""
        if self.driver:
            self.driver.quit()
            logger.info("浏览器已关闭")

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.quit()
