import logging
from PIL import Image
from io import BytesIO

logger = logging.getLogger(__name__)


class VerifyCodeHandler:
    """验证码处理器"""

    @staticmethod
    def save_screenshot(driver, filename="verify_code.png"):
        """保存验证码截图供手动识别"""
        try:
            driver.save_screenshot(filename)
            logger.info(f"验证码已保存到: {filename}")
            return filename
        except Exception as e:
            logger.error(f"保存验证码失败: {e}")
            return None

    @staticmethod
    def handle_image_verify(driver):
        """处理图形验证码（手动输入）"""
        try:
            # 保存验证码
            VerifyCodeHandler.save_screenshot(driver, "verify_code.png")
            
            # 等待用户手动输入
            code = input("请查看 verify_code.png 并输入验证码: ")
            
            if code:
                # 找到验证码输入框
                verify_input = driver.find_element("id", "verify_code")
                verify_input.send_keys(code)
                logger.info("验证码已提交")
                return True
            return False
            
        except Exception as e:
            logger.error(f"处理验证码失败: {e}")
            return False

    @staticmethod
    def handle_slide_verify(driver):
        """处理滑块验证（需要第三方API或手动处理）"""
        logger.warning("检测到滑块验证，请手动完成")
        input("请完成滑块验证后按 Enter 继续...")
        return True
