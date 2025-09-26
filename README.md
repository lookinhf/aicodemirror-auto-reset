# AICodeMirror 积分自动重置脚本

老王出品的暴躁技术流全自动化脚本！每天UTC+8 23:00自动登录并重置积分上限。

## 🚀 主要特性

- ✅ **全自动登录** - 支持用户名/密码自动登录
- ✅ **安全加密** - 密码加密存储，不会明文保存
- ✅ **智能识别** - 自动识别重置按钮和页面状态
- ✅ **智能时区** - 自动计算本地时间，对应北京时间23:00
- ✅ **夏令时适应** - 自动检测和适应夏令时变化，无需手动调整
- ✅ **定时执行** - 每天自动执行重置任务（智能时区转换）
- ✅ **详细日志** - 完整的操作日志和截图记录
- ✅ **异常处理** - 智能处理各种异常情况
- ✅ **多种模式** - 支持测试模式和生产模式
- ✅ **截图管理** - 自动清理旧截图，节省磁盘空间

## 📁 文件说明

```
resetClaudeCodeMark/
├── aicodemirror_auto_login.py     # 主脚本（含自动登录）
├── aicodemirror_simple.py         # 简单版本（手动登录）
├── setup_credentials.py           # 安全凭证设置工具
├── config_template.py             # 配置模板文件
├── README.md                      # 使用说明（本文件）
├── screenshots/                   # 截图保存目录（自动创建）
├── secure_config.json            # 加密的登录凭证（运行后生成）
└── aicodemirror_reset.log         # 运行日志（自动生成）
```

## 🛠️ 环境要求

- Python 3.9+
- conda环境 `flow`
- 已安装的依赖包：
  - `playwright`
  - `schedule`
  - `cryptography` (用于密码加密)

## 📋 安装步骤

### 1. 激活conda环境
```bash
conda activate flow
```

### 2. 安装依赖包
```bash
pip install playwright schedule cryptography
```

### 3. 设置登录凭证（安全方式）
```bash
python setup_credentials.py
```

按提示输入：
- AICodeMirror用户名/邮箱
- AICodeMirror密码
- 主密码（用于加密存储）

### 4. 验证凭证设置
```bash
python setup_credentials.py test
```

## 🎯 使用方法

### 方式1：命令行运行

#### 测试模式（推荐先运行）
```bash
python aicodemirror_auto_login.py test
```

#### 正式执行模式
```bash
python aicodemirror_auto_login.py run
```

#### 测试时区计算（推荐）
```bash
python aicodemirror_auto_login.py test-timezone
```

#### 启动定时任务
```bash
python aicodemirror_auto_login.py schedule
```

### 方式2：Git Bash运行

由于Windows的conda环境问题，也可以用Git Bash：

```bash
# 使用flow环境的Python直接运行
/c/Users/skyway/.conda/envs/flow/python.exe aicodemirror_auto_login.py test
```

## 🔐 安全设计

### 密码加密存储
- 使用`cryptography`库进行AES加密
- 密码经过PBKDF2-HMAC-SHA256密钥派生
- 加密密钥基于你设置的主密码生成
- 绝不明文存储登录密码

### 文件安全
- `secure_config.json` - 存储加密后的凭证
- `config_template.py` - 仅为模板，不包含真实密码
- 建议将`secure_config.json`添加到`.gitignore`

### 运行时安全
- 密码仅在内存中临时解密
- 日志文件不包含敏感信息
- 浏览器会话结束后自动清理

## ⚙️ 配置选项

在运行脚本时，你可以修改这些设置：

```python
# 在脚本中的配置项
LOGIN_TIMEOUT = 30          # 登录超时时间（秒）
SCREENSHOT_KEEP_DAYS = 3    # 截图保留天数
BEIJING_RESET_TIME = "23:00" # 北京时间重置时间（自动转换为本地时间）
HEADLESS_MODE = False       # 是否后台运行浏览器
```

## 📸 截图管理

脚本会在以下情况自动截图：
- 登录页面
- 登录成功后
- 找到重置按钮时
- 重置成功/失败后
- 出现错误时

截图文件命名规则：
- `login_page_YYYYMMDD_HHMMSS.png` - 登录页面
- `test_button_found_YYYYMMDD_HHMMSS.png` - 测试模式找到按钮
- `success_YYYYMMDD_HHMMSS.png` - 重置成功
- `error_YYYYMMDD_HHMMSS.png` - 出现错误

脚本会自动删除3天前的旧截图，避免磁盘空间浪费。

## 📊 日志系统

日志文件：`aicodemirror_reset.log`

日志级别：
- `INFO` - 正常操作信息
- `WARNING` - 警告信息（如重置次数已用完）
- `ERROR` - 错误信息（如登录失败、找不到按钮）

示例日志：
```
2025-09-25 23:00:01,234 - INFO - 🕙 Daily reset task triggered
2025-09-25 23:00:02,345 - INFO - Starting credit reset task with auto login...
2025-09-25 23:00:15,678 - INFO - ✅ Login successful!
2025-09-25 23:00:18,901 - INFO - Found reset button with selector: button:has-text("今日可用完")
2025-09-25 23:00:19,012 - INFO - 🔥 PRODUCTION MODE: Clicking reset button...
2025-09-25 23:00:22,345 - INFO - ✅ Credits reset successfully!
```

## 🚨 常见问题

### 1. 登录失败
**现象**：显示"❌ Auto login failed"
**解决**：
- 检查用户名/密码是否正确
- 确认网络连接正常
- 查看截图确认页面结构是否变化

### 2. 找不到重置按钮
**现象**：显示"Cannot find reset credits button"
**可能原因**：
- 今天的重置次数已经用完 (0/1)
- 网站页面结构发生变化
- 没有正确登录到dashboard页面

**解决方法**：
- 查看日志和截图确认具体情况
- 如果是(0/1)状态，等待明天再试
- 如果页面结构变化，需要更新按钮选择器

### 3. conda环境问题
**现象**：显示"conda: command not found"
**解决**：
- 确保在PowerShell或Git Bash中运行
- 使用完整Python路径：`/c/Users/skyway/.conda/envs/flow/python.exe`

### 4. 依赖包缺失
**现象**：ModuleNotFoundError
**解决**：
```bash
conda activate flow
pip install playwright schedule cryptography
```

## ⏰ 智能时区转换与定时任务

### 🌏 时区转换原理

脚本内置智能时区转换功能：
- **目标时间**：北京时间（UTC+8）23:00
- **自动计算**：根据你的系统时区自动转换对应的本地时间
- **动态适应**：支持夏令时自动调整
- **DST检测**：每6小时检测夏令时变化，自动重新调度
- **零维护**：夏令时切换时无需手动干预

### 🧪 测试时区转换

运行前建议先测试时区计算：
```bash
python aicodemirror_auto_login.py test-timezone
```

示例输出：
```
Current local time: 2025-09-26 03:52:09
Current Beijing time: 2025-09-26 08:52:09 CST
Time difference: Beijing is +5 hours ahead of your local time
✅ To run at Beijing 23:00, set scheduler to local 18:00
```

### Windows任务计划程序（推荐）

**重要**：使用脚本自动计算的本地时间，不是北京时间23:00！

1. 先运行`python aicodemirror_auto_login.py test-timezone`查看本地执行时间
2. 打开"任务计划程序"
3. 创建基本任务
4. 设置每天**本地计算时间**运行（例如18:00对应UTC+3时区）
5. 操作设置为运行程序：
   ```
   程序: C:\Users\skyway\.conda\envs\flow\python.exe
   参数: aicodemirror_auto_login.py run
   起始位置: D:\Users\skyway\Documents\automation\resetClaudeCodeMark
   ```

### Python内置调度器（智能时区）

直接运行：
```bash
python aicodemirror_auto_login.py schedule
```

这会：
1. **自动计算**本地执行时间（对应北京23:00）
2. 启动一个持续运行的调度器
3. 每天在计算的本地时间自动执行重置任务
4. **自动监控**夏令时变化，必要时重新调度
5. 显示详细的时区转换信息

## 🔄 版本历史

### v1.0 - 基础版本
- 支持手动登录
- 基本的按钮识别和点击功能

### v2.0 - 自动登录版本
- 添加全自动登录功能
- 密码加密存储
- 改进的错误处理

### v3.0 - 完整自动化版本
- 定时任务支持
- 完整的日志系统
- 智能截图管理
- 多种运行模式

### v4.0 - 智能时区版本
- 智能时区转换功能
- 自动计算本地执行时间（对应北京23:00）
- 支持夏令时自动调整
- 新增时区测试命令

### v4.1 - 夏令时自动适应版本
- 自动检测夏令时变化（每6小时检查）
- 智能重新调度，无需手动干预
- 零维护的DST处理机制
- 增强的时区监控和日志

## 💡 提示和建议

1. **首次使用**：建议先运行测试模式，确认一切正常
2. **夏令时无忧**：脚本自动处理夏令时变化，无需手动调整时间
3. **密码安全**：主密码要记住，忘记了就需要重新设置凭证
4. **定期检查**：偶尔查看日志，确认脚本正常运行
5. **网络稳定**：确保运行环境网络稳定，避免连接超时
6. **备份重要**：可以备份`secure_config.json`文件

## 🆘 技术支持

如果遇到问题：
1. 查看日志文件：`aicodemirror_reset.log`
2. 查看截图文件，了解具体页面状态
3. 尝试手动登录网站，确认账号状态正常
4. 检查网络连接和防火墙设置

## ⚠️ 免责声明

本脚本仅供学习和个人使用。使用者需要：
- 遵守AICodeMirror的服务条款
- 承担使用脚本的风险
- 不要用于商业用途或恶意行为

---

**老王暴躁技术流出品 🚀**

*"代码不规范，老王两行泪！"*