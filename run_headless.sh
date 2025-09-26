#!/bin/bash
# 简化版启动脚本 - 不需要Xvfb

cd ~/aicodemirror
source venv/bin/activate

# 设置环境变量
export TZ=Asia/Shanghai

# 直接运行（纯headless模式）
python aicodemirror_headless.py run

echo "Reset task completed at $(date)" >> ~/aicodemirror/cron.log