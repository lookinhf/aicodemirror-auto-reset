# VPS部署指南 - AICodeMirror自动重置脚本

老王出品的VPS部署完全指南，让你的脚本24/7稳定运行！

## 🚀 部署准备

### 1. VPS环境要求
- **系统**：Ubuntu 20.04+ 或 CentOS 7+
- **内存**：最少1GB（推荐2GB）
- **硬盘**：最少10GB可用空间
- **网络**：能正常访问AICodeMirror网站

### 2. 检查VPS时区
```bash
# 查看当前时区
timedatectl

# 如果不是Asia/Shanghai，设置为北京时间
sudo timedatectl set-timezone Asia/Shanghai

# 验证时间
date
```

## 📦 环境安装

### 1. 更新系统包
```bash
# Ubuntu/Debian
sudo apt update && sudo apt upgrade -y

# CentOS/RHEL
sudo yum update -y
```

### 2. 安装Python 3.9+
```bash
# Ubuntu
sudo apt install python3 python3-pip python3-venv -y

# CentOS
sudo yum install python3 python3-pip -y
```

### 3. 安装Playwright依赖
```bash
# Ubuntu - 安装浏览器依赖
sudo apt install -y \
    libnss3 \
    libatk-bridge2.0-0 \
    libdrm2 \
    libxcomposite1 \
    libxdamage1 \
    libxrandr2 \
    libgbm1 \
    libxss1 \
    libasound2 \
    libatspi2.0-0 \
    libgtk-3-0

# CentOS - 安装浏览器依赖
sudo yum install -y \
    nss \
    atk \
    cups-libs \
    gtk3 \
    libdrm \
    libXcomposite \
    libXdamage \
    libXrandr \
    libgbm \
    libXScrnSaver \
    alsa-lib
```

## 🔧 脚本部署

### 1. 创建工作目录
```bash
mkdir -p ~/aicodemirror
cd ~/aicodemirror
```

### 2. 创建虚拟环境
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. 安装Python包
```bash
pip install --upgrade pip
pip install playwright schedule cryptography
```

### 4. 安装Playwright浏览器
```bash
playwright install chromium
```

### 5. 上传脚本文件
将以下文件上传到VPS的 `~/aicodemirror/` 目录：
- `aicodemirror_auto_login.py`
- `setup_credentials.py`

```bash
# 上传方法1：使用scp
scp aicodemirror_auto_login.py setup_credentials.py user@your-vps-ip:~/aicodemirror/

# 上传方法2：使用SFTP客户端（如FileZilla）

# 上传方法3：在VPS上直接创建文件
nano aicodemirror_auto_login.py
# 复制粘贴脚本内容
```

### 6. 设置执行权限
```bash
chmod +x *.py
```

## 🔐 安全凭证设置

### 1. 设置登录凭证
```bash
cd ~/aicodemirror
source venv/bin/activate
python setup_credentials.py
```

按提示输入：
- AICodeMirror用户名/邮箱
- AICodeMirror密码
- 主密码（用于加密）

### 2. 验证凭证
```bash
python setup_credentials.py test
```

## 🧪 测试运行

### 1. 测试模式
```bash
cd ~/aicodemirror
source venv/bin/activate

# 测试自动登录和按钮识别
python aicodemirror_auto_login.py test
```

如果测试成功，应该看到：
```
✅ Login successful!
✅ Confirmed: All popups are closed (likely by ESC key)
Found reset button: 今日可用完(1/1)
🧪 TEST MODE: Found button, won't click
```

### 2. 正式运行测试（可选）
```bash
# 如果想真正点击一次测试
python aicodemirror_auto_login.py run
```

## ⏰ 设置定时任务

### 1. 创建启动脚本
```bash
cat > ~/aicodemirror/run_reset.sh << 'EOF'
#!/bin/bash
cd ~/aicodemirror
source venv/bin/activate

# 设置环境变量
export DISPLAY=:99
export TZ=Asia/Shanghai

# 启动虚拟显示（headless浏览器需要）
Xvfb :99 -screen 0 1920x1080x24 &
XVFB_PID=$!

# 等待显示启动
sleep 2

# 运行脚本
python aicodemirror_auto_login.py run

# 清理
kill $XVFB_PID 2>/dev/null
EOF

chmod +x ~/aicodemirror/run_reset.sh
```

### 2. 安装Xvfb（虚拟显示）
```bash
# Ubuntu
sudo apt install xvfb -y

# CentOS
sudo yum install xorg-x11-server-Xvfb -y
```

### 3. 设置crontab定时任务
```bash
# 编辑crontab
crontab -e

# 添加以下行（每天23:00执行）
0 23 * * * /home/$(whoami)/aicodemirror/run_reset.sh >> /home/$(whoami)/aicodemirror/cron.log 2>&1

# 验证crontab设置
crontab -l
```

### 4. 验证定时任务
```bash
# 临时测试（1分钟后执行）
# 先获取当前时间
date
# 设置1分钟后的测试任务
# 例如现在是15:30，设置15:31执行
# 31 15 * * * /home/$(whoami)/aicodemirror/run_reset.sh >> /home/$(whoami)/aicodemirror/test.log 2>&1

# 等待执行后检查日志
tail -f ~/aicodemirror/test.log
```

## 📊 监控和日志

### 1. 查看脚本日志
```bash
tail -f ~/aicodemirror/aicodemirror_reset.log
```

### 2. 查看cron日志
```bash
tail -f ~/aicodemirror/cron.log
```

### 3. 查看系统cron日志
```bash
# Ubuntu
sudo tail -f /var/log/syslog | grep cron

# CentOS
sudo tail -f /var/log/cron
```

### 4. 检查截图
```bash
ls -la ~/aicodemirror/screenshots/
```

## 🛠️ 故障排除

### 1. 浏览器启动失败
```bash
# 检查是否缺少依赖
ldd $(python -c "import playwright; print(playwright._impl._path_utils.get_browser_path('chromium'))") | grep "not found"

# 安装缺失的依赖
sudo apt install -y libglib2.0-0 libgconf-2-4
```

### 2. 显示问题
```bash
# 检查Xvfb是否正常
ps aux | grep Xvfb

# 手动启动Xvfb测试
Xvfb :99 -screen 0 1920x1080x24 &
export DISPLAY=:99
```

### 3. 时区问题
```bash
# 确认时区设置
echo $TZ
date
```

### 4. 网络问题
```bash
# 测试网站访问
curl -I https://www.aicodemirror.com/dashboard

# 检查DNS解析
nslookup aicodemirror.com
```

## 🔒 安全建议

### 1. SSH密钥认证
```bash
# 生成SSH密钥对（在本地执行）
ssh-keygen -t ed25519 -C "your_email@example.com"

# 将公钥上传到VPS
ssh-copy-id user@your-vps-ip

# 禁用密码登录（可选）
sudo nano /etc/ssh/sshd_config
# 设置：PasswordAuthentication no
sudo systemctl restart sshd
```

### 2. 防火墙设置
```bash
# Ubuntu - 启用ufw防火墙
sudo ufw enable
sudo ufw allow 22/tcp  # SSH端口

# CentOS - 配置firewalld
sudo systemctl enable firewalld
sudo firewall-cmd --permanent --add-service=ssh
sudo firewall-cmd --reload
```

### 3. 定期更新
```bash
# 创建自动更新脚本
cat > ~/aicodemirror/update.sh << 'EOF'
#!/bin/bash
cd ~/aicodemirror
source venv/bin/activate
pip install --upgrade playwright schedule cryptography
playwright install chromium
EOF

chmod +x ~/aicodemirror/update.sh

# 每周日凌晨2点自动更新
# 在crontab中添加：
# 0 2 * * 0 /home/$(whoami)/aicodemirror/update.sh >> /home/$(whoami)/aicodemirror/update.log 2>&1
```

## 🎯 完整部署检查清单

- [ ] VPS时区设置为Asia/Shanghai
- [ ] Python 3.9+安装完成
- [ ] 虚拟环境创建并激活
- [ ] Playwright和依赖包安装完成
- [ ] 脚本文件上传完成
- [ ] 登录凭证设置并验证
- [ ] 测试模式运行成功
- [ ] Xvfb虚拟显示安装
- [ ] crontab定时任务设置
- [ ] 日志目录创建
- [ ] 防火墙和SSH安全配置

## 💡 优化建议

### 1. 资源使用监控
```bash
# 添加资源监控脚本
cat > ~/aicodemirror/monitor.sh << 'EOF'
#!/bin/bash
echo "=== $(date) ===" >> ~/aicodemirror/monitor.log
echo "Memory usage:" >> ~/aicodemirror/monitor.log
free -h >> ~/aicodemirror/monitor.log
echo "Disk usage:" >> ~/aicodemirror/monitor.log
df -h >> ~/aicodemirror/monitor.log
echo "" >> ~/aicodemirror/monitor.log
EOF

chmod +x ~/aicodemirror/monitor.sh

# 每小时监控一次
# 在crontab中添加：
# 0 * * * * /home/$(whoami)/aicodemirror/monitor.sh
```

### 2. 失败重试机制
```bash
# 修改run_reset.sh添加重试逻辑
cat > ~/aicodemirror/run_reset.sh << 'EOF'
#!/bin/bash
cd ~/aicodemirror
source venv/bin/activate

export DISPLAY=:99
export TZ=Asia/Shanghai

Xvfb :99 -screen 0 1920x1080x24 &
XVFB_PID=$!
sleep 2

# 最多重试3次
for i in {1..3}; do
    echo "Attempt $i at $(date)" >> ~/aicodemirror/cron.log

    if python aicodemirror_auto_login.py run; then
        echo "Success on attempt $i" >> ~/aicodemirror/cron.log
        break
    else
        echo "Failed attempt $i, waiting 10 minutes..." >> ~/aicodemirror/cron.log
        sleep 600  # 等待10分钟再重试
    fi
done

kill $XVFB_PID 2>/dev/null
EOF
```

---

**老王VPS部署指南完毕！** 🚀

按照这个指南，你的脚本就能在VPS上稳定运行了，再也不用担心本地电脑关机的问题！