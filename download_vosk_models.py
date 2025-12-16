#!/usr/bin/env python3
"""
Vosk语音识别模型下载脚本
自动下载中文和英文语音识别模型
"""

import os
import sys
import argparse
import requests
import zipfile
import shutil
from pathlib import Path

def download_file(url, filename):
    """下载文件并显示进度"""
    response = requests.get(url, stream=True)
    total_size = int(response.headers.get('content-length', 0))
    
    with open(filename, 'wb') as f:
        downloaded = 0
        for chunk in response.iter_content(chunk_size=8192):
            if chunk:
                f.write(chunk)
                downloaded += len(chunk)
                if total_size > 0:
                    progress = (downloaded / total_size) * 100
                    print(f"\r下载进度: {progress:.1f}%", end="", flush=True)
    
    print()  # 换行
    return True

def extract_zip(zip_path, extract_to):
    """解压ZIP文件"""
    print(f"解压文件到: {extract_to}")
    with zipfile.ZipFile(zip_path, 'r') as zip_ref:
        zip_ref.extractall(extract_to)
    
    # 删除ZIP文件
    os.remove(zip_path)
    print("清理临时文件完成")

def download_vosk_model(language):
    """下载指定语言的Vosk模型"""
    
    # 模型下载链接
    models = {
        'zh': {
            'url': 'https://alphacephei.com/vosk/models/vosk-model-small-zh-cn-0.22.zip',
            'name': 'vosk-model-small-zh-cn-0.22',
            'size': '40MB'
        },
        'en': {
            'url': 'https://alphacephei.com/vosk/models/vosk-model-small-en-us-0.15.zip',
            'name': 'vosk-model-small-en-us-0.15',
            'size': '40MB'
        }
    }
    
    if language not in models:
        print(f"错误: 不支持的语言 '{language}'")
        return False
    
    model_info = models[language]
    model_dir = Path("vosk-model")
    
    # 检查模型是否已存在
    target_dir = model_dir / model_info['name']
    if target_dir.exists():
        print(f"{model_info['name']} 模型已存在，跳过下载")
        return True
    
    print(f"开始下载 {model_info['name']} 模型 ({model_info['size']})...")
    
    # 创建模型目录
    model_dir.mkdir(exist_ok=True)
    
    # 下载模型
    zip_filename = f"{model_info['name']}.zip"
    zip_path = model_dir / zip_filename
    
    try:
        download_file(model_info['url'], zip_path)
        
        # 解压模型
        extract_zip(zip_path, model_dir)
        
        print(f"✓ {model_info['name']} 模型下载完成")
        return True
        
    except Exception as e:
        print(f"✗ 下载失败: {e}")
        # 清理失败的文件
        if zip_path.exists():
            zip_path.unlink()
        return False

def main():
    parser = argparse.ArgumentParser(description='下载Vosk语音识别模型')
    parser.add_argument('--lang', choices=['zh', 'en', 'all'], default='all',
                       help='指定下载的语言模型 (zh: 中文, en: 英文, all: 全部)')
    parser.add_argument('--force', action='store_true',
                       help='强制重新下载，即使模型已存在')
    
    args = parser.parse_args()
    
    print("=" * 50)
    print("Vosk语音识别模型下载工具")
    print("=" * 50)
    
    # 处理强制下载
    if args.force:
        model_dir = Path("vosk-model")
        if model_dir.exists():
            print("强制重新下载，删除现有模型...")
            shutil.rmtree(model_dir)
    
    # 确定要下载的语言
    languages_to_download = []
    if args.lang == 'all':
        languages_to_download = ['zh', 'en']
    else:
        languages_to_download = [args.lang]
    
    # 下载模型
    success_count = 0
    for lang in languages_to_download:
        if download_vosk_model(lang):
            success_count += 1
        print()  # 空行分隔
    
    # 显示结果
    print("=" * 50)
    if success_count == len(languages_to_download):
        print("✓ 所有模型下载完成!")
        print(f"模型位置: {Path('vosk-model').absolute()}")
    else:
        print(f"⚠ 部分模型下载失败 ({success_count}/{len(languages_to_download)})")
    
    # 使用说明
    print("\n使用说明:")
    print("1. 确保模型目录 'vosk-model' 与应用程序在同一目录")
    print("2. 在代码中使用: from vosk import Model, KaldiRecognizer")
    print("3. 加载模型: model = Model('vosk-model/vosk-model-small-zh-cn-0.22')")
    print("=" * 50)

if __name__ == "__main__":
    main()