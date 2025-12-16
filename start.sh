#!/bin/bash

echo "========================================"
echo "   音乐AI处理工具 - 启动脚本"
echo "========================================"
echo

# 检查Python是否安装
if ! command -v python3 &> /dev/null; then
    echo "[错误] 未找到Python3，请先安装Python 3.8或更高版本"
    echo "Ubuntu/Debian: sudo apt install python3 python3-pip"
    echo "macOS: brew install python3"
    exit 1
fi

echo "[✓] Python环境检测通过"

# 检查FFmpeg是否安装
if ! command -v ffmpeg &> /dev/null; then
    echo "[警告] 未找到FFmpeg，音频处理功能可能受限"
    echo "Ubuntu/Debian: sudo apt install ffmpeg"
    echo "macOS: brew install ffmpeg"
    echo
fi

echo "[✓] 环境检查完成"

# 检查依赖是否已安装
if [ ! -d "venv" ]; then
    echo "[信息] 创建Python虚拟环境..."
    python3 -m venv venv
    echo "[✓] 虚拟环境创建完成"
fi

echo "[信息] 激活虚拟环境并安装依赖..."
source venv/bin/activate

# 安装依赖
if [ ! -f "requirements_installed.txt" ]; then
    echo "[信息] 正在安装Python依赖包..."
    pip install -r requirements.txt
    if [ $? -ne 0 ]; then
        echo "[错误] 依赖安装失败，请检查网络连接"
        exit 1
    fi
    echo "requirements_installed" > requirements_installed.txt
    echo "[✓] 依赖安装完成"
else
    echo "[✓] 依赖已安装，跳过安装步骤"
fi

# 检查模型是否已下载
if [ ! -d "pretrained_models/2stems" ]; then
    echo "[信息] 正在下载Spleeter音轨分离模型..."
    python3 download_model.py
    if [ $? -ne 0 ]; then
        echo "[错误] 模型下载失败"
        exit 1
    fi
    echo "[✓] 音轨分离模型下载完成"
else
    echo "[✓] 音轨分离模型已存在"
fi

if [ ! -d "vosk-model" ]; then
    echo "[信息] 正在下载Vosk语音识别模型..."
    python3 download_vosk_models.py
    if [ $? -ne 0 ]; then
        echo "[警告] Vosk模型下载失败，将使用备选方案"
    fi
    echo "[✓] 语音识别模型下载完成"
else
    echo "[✓] 语音识别模型已存在"
fi

echo
echo "========================================"
echo "   启动音乐AI处理工具..."
echo "   应用将在 http://localhost:5000 启动"
echo "   按 Ctrl+C 停止服务"
echo "========================================"
echo

# 启动Flask应用
python3 app.py