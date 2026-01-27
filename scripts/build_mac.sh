#!/bin/bash

# Mac 打包脚本

cd "$(dirname "$0")/.."

echo "开始打包 Mac 版本..."

# 安装依赖
pip install -r requirements.txt

# 打包
pyinstaller \
    --name "财务报表填充工具" \
    --windowed \
    --onefile \
    --add-data "src:src" \
    --hidden-import="customtkinter" \
    --hidden-import="pandas" \
    --hidden-import="openpyxl" \
    --hidden-import="numpy" \
    --collect-all customtkinter \
    src/main.py

echo "打包完成！"
echo "输出文件: dist/财务报表填充工具"
