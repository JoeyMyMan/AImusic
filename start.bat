@echo off
echo ========================================
echo   音乐AI处理工具 - 启动脚本
echo ========================================
echo.

REM 检查Python是否安装
python --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未找到Python，请先安装Python 3.8或更高版本
    echo 下载地址: https://www.python.org/downloads/
    pause
    exit /b 1
)

echo [✓] Python环境检测通过

REM 检查FFmpeg是否安装
ffmpeg -version >nul 2>&1
if errorlevel 1 (
    echo [警告] 未找到FFmpeg，音频处理功能可能受限
    echo 请确保FFmpeg已安装并添加到PATH环境变量
    echo.
)

echo [✓] 环境检查完成

REM 检查依赖是否已安装
if not exist "venv" (
    echo [信息] 创建Python虚拟环境...
    python -m venv venv
    echo [✓] 虚拟环境创建完成
)

echo [信息] 激活虚拟环境并安装依赖...
call venv\Scripts\activate.bat

REM 安装依赖
if not exist "requirements_installed.txt" (
    echo [信息] 正在安装Python依赖包...
    pip install -r requirements.txt
    if errorlevel 1 (
        echo [错误] 依赖安装失败，请检查网络连接
        pause
        exit /b 1
    )
    echo requirements_installed > requirements_installed.txt
    echo [✓] 依赖安装完成
) else (
    echo [✓] 依赖已安装，跳过安装步骤
)

REM 检查模型是否已下载
if not exist "pretrained_models\2stems" (
    echo [信息] 正在下载Spleeter音轨分离模型...
    python download_model.py
    if errorlevel 1 (
        echo [错误] 模型下载失败
        pause
        exit /b 1
    )
    echo [✓] 音轨分离模型下载完成
) else (
    echo [✓] 音轨分离模型已存在
)

if not exist "vosk-model" (
    echo [信息] 正在下载Vosk语音识别模型...
    python download_vosk_models.py
    if errorlevel 1 (
        echo [警告] Vosk模型下载失败，将使用备选方案
    )
    echo [✓] 语音识别模型下载完成
) else (
    echo [✓] 语音识别模型已存在
)

echo.
echo ========================================
echo   启动音乐AI处理工具...
echo   应用将在 http://localhost:5000 启动
echo   按 Ctrl+C 停止服务
echo ========================================
echo.

REM 启动Flask应用
python app.py

pause