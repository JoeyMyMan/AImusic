#!/usr/bin/env python3
"""
Spleeter模型下载脚本
自动下载和配置Spleeter音轨分离模型
"""

import os
import sys
import argparse
import requests
import tarfile
import shutil
from pathlib import Path

def download_spleeter_model():
    """下载Spleeter 2stems模型"""
    
    # Spleeter模型信息
    model_url = "https://github.com/deezer/spleeter/releases/download/v1.4.0/2stems.tar.gz"
    model_name = "2stems"
    model_dir = Path("pretrained_models")
    
    # 检查模型是否已存在
    target_dir = model_dir / model_name
    if target_dir.exists():
        print("Spleeter 2stems模型已存在，跳过下载")
        return True
    
    print("开始下载Spleeter 2stems模型...")
    print("模型大小: 约100MB")
    
    # 创建模型目录
    model_dir.mkdir(exist_ok=True)
    
    # 下载模型
    tar_filename = f"{model_name}.tar.gz"
    tar_path = model_dir / tar_filename
    
    try:
        # 下载文件
        response = requests.get(model_url, stream=True)
        total_size = int(response.headers.get('content-length', 0))
        
        with open(tar_path, 'wb') as f:
            downloaded = 0
            for chunk in response.iter_content(chunk_size=8192):
                if chunk:
                    f.write(chunk)
                    downloaded += len(chunk)
                    if total_size > 0:
                        progress = (downloaded / total_size) * 100
                        print(f"\r下载进度: {progress:.1f}%", end="", flush=True)
        
        print()  # 换行
        
        # 解压模型
        print("解压模型文件...")
        with tarfile.open(tar_path, 'r:gz') as tar:
            tar.extractall(model_dir)
        
        # 删除临时文件
        os.remove(tar_path)
        
        print("✓ Spleeter 2stems模型下载完成")
        return True
        
    except Exception as e:
        print(f"✗ 下载失败: {e}")
        # 清理失败的文件
        if tar_path.exists():
            tar_path.unlink()
        return False

def check_ffmpeg():
    """检查FFmpeg是否安装"""
    try:
        import subprocess
        result = subprocess.run(['ffmpeg', '-version'], 
                              capture_output=True, text=True)
        if result.returncode == 0:
            print("✓ FFmpeg已安装")
            return True
        else:
            print("⚠ FFmpeg未安装或未在PATH中")
            return False
    except:
        print("⚠ FFmpeg未安装或未在PATH中")
        return False

def create_model_config():
    """创建模型配置文件"""
    config_content = """# Spleeter模型配置
model_dir = "pretrained_models"
stems_config = {
    "2stems": {
        "vocals": "vocals.wav",
        "accompaniment": "accompaniment.wav"
    }
}

# 音频处理参数
audio_params = {
    "sample_rate": 22050,  # 22.05kHz采样率
    "bitrate": "128k",
    "format": "wav"
}
"""
    
    config_path = Path("model_config.py")
    if not config_path.exists():
        with open(config_path, 'w', encoding='utf-8') as f:
            f.write(config_content)
        print("✓ 模型配置文件已创建")

def main():
    parser = argparse.ArgumentParser(description='下载和配置Spleeter音轨分离模型')
    parser.add_argument('--force', action='store_true',
                       help='强制重新下载模型')
    
    args = parser.parse_args()
    
    print("=" * 50)
    print("Spleeter音轨分离模型下载工具")
    print("=" * 50)
    
    # 检查FFmpeg
    if not check_ffmpeg():
        print("\n⚠ 请先安装FFmpeg:")
        print("Windows: 下载并添加到PATH")
        print("macOS: brew install ffmpeg")
        print("Linux: sudo apt install ffmpeg")
        print("=" * 50)
    
    # 处理强制下载
    if args.force:
        model_dir = Path("pretrained_models")
        if model_dir.exists():
            print("强制重新下载，删除现有模型...")
            shutil.rmtree(model_dir)
    
    # 下载模型
    if download_spleeter_model():
        # 创建配置文件
        create_model_config()
        
        print("\n" + "=" * 50)
        print("✓ 模型配置完成!")
        print(f"模型位置: {Path('pretrained_models').absolute()}")
        
        # 使用说明
        print("\n使用说明:")
        print("1. 确保模型目录 'pretrained_models' 与应用程序在同一目录")
        print("2. 在代码中导入: from spleeter.separator import Separator")
        print("3. 加载模型: separator = Separator('spleeter:2stems')")
        print("4. 分离音轨: separator.separate_to_file('audio.mp3', 'output/')")
        
    else:
        print("\n✗ 模型下载失败，请检查网络连接")
    
    print("=" * 50)

if __name__ == "__main__":
    main()