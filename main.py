#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
大麦网自动抢票系统 - 主程序入口
"""

import logging
import logging.config
import time
import sys
from pathlib import Path

import yaml
from selenium.webdriver.support.ui import WebDriverWait

from config.settings import CONFIG_FILE, LOG_CONFIG, DEFAULT_TIMEOUT
from src.login import LoginBase
from src.search import ConcertFinder
from src.grab import GrabEngine
from src.pay import WeixinPayHandler, AliPayHandler
from src.notify import Notifier

# 配置日志
logging.config.dictConfig(LOG_CONFIG)
logger = logging.getLogger(__name__)


class TicketGrabberApp:
    """主应用类"""

    def __init__(self, config_file: str = None):
        """
        初始化应用
        
        Args:
            config_file: 配置文件路径
        """
        self.config_file = config_file or CONFIG_FILE
        self.config = self._load_config()
        self.driver = None
        self.wait = None
        self.notifier = Notifier(self.config.get('notify', {}))

    def _load_config(self) -> dict:
        """
        加载配置文件
        """
        try:
            if not Path(self.config_file).exists():
                logger.error(f"配置文件不存在: {self.config_file}")
                logger.info("请复制 config/config.yaml.example 并修改为 config/config.yaml")
                sys.exit(1)
            
            with open(self.config_file, 'r', encoding='utf-8') as f:
                config = yaml.safe_load(f)
            
            logger.info("✓ 配置文件加载成功")
            return config
            
        except Exception as e:
            logger.error(f"配置文件加载失败: {e}")
            sys.exit(1)

    def run(self):
        """
        主流程
        """
        try:
            logger.info("="*50)
            logger.info("🎫 大麦网自动抢票系统启动")
            logger.info("="*50)
            
            # 初始化登录
            logger.info("\n[1/5] 初始化浏览器...")
            login_handler = LoginBase(self.config['account'])
            login_handler.init_driver(
                headless=self.config['advanced'].get('headless', False),
                proxy=self.config['advanced'].get('proxy')
            )
            self.driver = login_handler.driver
            self.wait = WebDriverWait(self.driver, DEFAULT_TIMEOUT)
            
            # 登录大麦网
            logger.info("\n[2/5] 登录大麦网...")
            if self.config['account']['login_method'] == 'qrcode':
                if not login_handler.login_with_qrcode():
                    raise Exception("二维码登录失败")
            else:
                if not login_handler.login_with_phone(
                    self.config['account']['phone'],
                    self.config['account']['password']
                ):
                    raise Exception("手机号登录失败")
            
            time.sleep(2)
            
            # 搜索演唱会
            logger.info("\n[3/5] 搜索演唱会...")
            finder = ConcertFinder(self.driver, self.wait)
            target = self.config['target']
            concerts = finder.search_concert(target['singer'], target.get('city', ''))
            
            if not concerts:
                raise Exception("未找到相关演唱会")
            
            logger.info(f"找到 {len(concerts)} 场演唱会:")
            for i, concert in enumerate(concerts, 1):
                logger.info(f"{i}. {concert['title']} - {concert['venue']} - {concert['date']}")
            
            # 获取演唱会详情
            concert_url = concerts[0]['url']
            logger.info(f"\n选择第一场: {concerts[0]['title']}")
            
            details = finder.get_performance_details(concert_url, target.get('date'))
            
            if not details['shows']:
                raise Exception(f"未找到指定日期的演出: {target.get('date')}")
            
            # 抢票
            logger.info("\n[4/5] 开始抢票...")
            grab_engine = GrabEngine(self.driver, self.wait, self.config)
            
            if grab_engine.grab_ticket(
                concert_url,
                target['date'],
                target['price_level']
            ):
                logger.info("✓ 成功进入支付阶段")
                
                # 支付
                logger.info("\n[5/5] 处理支付...")
                payment_method = self.config['payment']['method']
                
                if payment_method == 'weixin':
                    pay_handler = WeixinPayHandler(self.driver, self.wait)
                    if pay_handler.auto_pay():
                        self._notify_success(target)
                    else:
                        logger.warning("微信支付处理失败")
                
                elif payment_method == 'alipay':
                    pay_handler = AliPayHandler(self.driver, self.wait)
                    if pay_handler.auto_pay():
                        self._notify_success(target)
                    else:
                        logger.warning("支付宝支付处理失败")
            else:
                raise Exception("抢票失败")
            
            logger.info("\n" + "="*50)
            logger.info("✓ 流程完成！")
            logger.info("="*50)
            
        except Exception as e:
            logger.error(f"\n✗ 程序出错: {e}")
            self.notifier.send_failure_notification(str(e))
        
        finally:
            logger.info("\n正在关闭浏览器...")
            if self.driver:
                self.driver.quit()

    def _notify_success(self, target: dict):
        """
        发送成功通知
        """
        ticket_info = {
            'concert': target.get('singer', ''),
            'date': target.get('date', ''),
            'price': target.get('price_level', '')
        }
        self.notifier.send_success_notification(ticket_info)


def main():
    """程序入口"""
    try:
        app = TicketGrabberApp()
        app.run()
    except KeyboardInterrupt:
        logger.info("\n程序被用户中断")
    except Exception as e:
        logger.error(f"致命错误: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()
