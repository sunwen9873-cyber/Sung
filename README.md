# 🎫 大麦网自动抢票系统

一个轻量级的个人自用自动抢票工具，支持自动登录、搜索演唱会、秒杀抢票、自动支付（微信/支付宝）。

## ✨ 功能特性

- ✅ 大麦网自动登录（账密/二维码）
- ✅ 演唱会搜索与监控
- ✅ 开售秒杀自动抢票
- ✅ 支持微信/支付宝支付
- ✅ 抢票成功实时通知
- ✅ 简单CLI界面配置

## 📋 使用步骤

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置信息

编辑 `config/config.yaml`：

```yaml
# 登录信息
account:
  phone: "your_phone_number"  # 账号
  password: "your_password"   # 密码

# 抢票参数
target:
  singer: "Taylor Swift"      # 歌手名
  city: "北京"               # 城市
  date: "2026-12-25"         # 演唱会日期
  price_level: "中票"        # 票价等级

# 支付方式
payment:
  method: "weixin"  # weixin 或 alipay

# 通知设置
notify:
  enabled: true
  method: "email"   # email, dingtalk, wechat
```

### 3. 运行抢票

```bash
python main.py
```

## 🏗️ 项目结构

```
Sung/
├── src/
│   ├── login/              # 登录模块
│   │   ├── __init__.py
│   │   ├── base_login.py   # 登录基类
│   │   └── handlers.py     # 验证码处理
│   ├── search/             # 搜索监控模块
│   │   ├── __init__.py
│   │   └── concert_finder.py
│   ├── grab/               # 抢票核心
│   │   ├── __init__.py
│   │   ├── grab_engine.py  # 秒杀引擎
│   │   └── strategies.py   # 抢票策略
│   ├── pay/                # 支付模块
│   │   ├── __init__.py
│   │   ├── weixin_pay.py
│   │   └── alipay_handler.py
│   └── notify/             # 通知服务
│       ├── __init__.py
│       └── notifier.py
├── config/
│   ├── config.yaml         # 用户配置
│   └── settings.py         # 全局设置
├── logs/                   # 日志文件夹
├── main.py                 # 程序入口
├── requirements.txt        # 依赖列表
└── README.md
```

## 🔧 依赖说明

- `selenium`: 浏览器自动化
- `requests`: HTTP请求
- `PyYAML`: 配置文件解析
- `APScheduler`: 定时任务
- `Pillow`: 图片处理（验证码）

## ⚠️ 免责声明

本工具仅供个人学习研究使用，不得用于商业目的或倒票。使用者需自行承担因使用本工具而产生的所有后果，作者不承担任何责任。
