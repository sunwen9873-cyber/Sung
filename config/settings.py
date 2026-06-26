import os
from pathlib import Path

# 项目根目录
BASE_DIR = Path(__file__).resolve().parent.parent

# 配置文件路径
CONFIG_FILE = BASE_DIR / 'config' / 'config.yaml'

# 日志目录
LOG_DIR = BASE_DIR / 'logs'
LOG_DIR.mkdir(exist_ok=True)

# 日志配置
LOG_CONFIG = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'standard': {
            'format': '%(asctime)s [%(levelname)s] %(name)s: %(message)s'
        },
    },
    'handlers': {
        'console': {
            'class': 'logging.StreamHandler',
            'level': 'INFO',
            'formatter': 'standard',
        },
        'file': {
            'class': 'logging.FileHandler',
            'level': 'DEBUG',
            'formatter': 'standard',
            'filename': LOG_DIR / 'ticket_grabber.log',
        },
    },
    'loggers': {
        '': {
            'handlers': ['console', 'file'],
            'level': 'DEBUG',
            'propagate': True
        }
    }
}

# 大麦网相关常量
DATIE_URL = "https://www.damai.cn/"
API_SEARCH = "https://search.damai.cn/search"
API_PERFORMANCE = "https://detail.damai.cn/item.htm"

# 浏览器驱动配置
CHROME_DRIVER_PATH = None  # 自动检测，或指定路径
FIREFOX_DRIVER_PATH = None

# 超时时间
DEFAULT_TIMEOUT = 30
WAIT_TIMEOUT = 10

# 抢票相关
GRAB_RETRY_COUNT = 3
GRAB_TIMEOUT = 60  # 秒

# 验证码处理
VERIFY_CODE_MAX_RETRIES = 3
