#!/usr/bin/env python3
"""
音频处理功能测试脚本
测试音轨分离、旋律提取、歌词识别等功能
"""

import os
import sys
import numpy as np
from pathlib import Path

# 添加当前目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from music_processor import MusicProcessor

def create_test_audio():
    """创建测试音频文件"""
    import librosa
    import soundfile as sf
    
    # 创建测试目录
    test_dir = Path("test_audio")
    test_dir.mkdir(exist_ok=True)
    
    # 生成简单的测试音频（正弦波）
    duration = 5  # 5秒
    sample_rate = 22050
    
    # 生成基频（人声）
    t = np.linspace(0, duration, int(sample_rate * duration))
    
    # 人声部分（多个频率叠加）
    vocal_freqs = [220, 440, 660]  # A3, A4, E5
    vocal_signal = np.zeros_like(t)
    for freq in vocal_freqs:
        vocal_signal += 0.3 * np.sin(2 * np.pi * freq * t)
    
    # 伴奏部分（和弦）
    chord_freqs = [261.63, 329.63, 392.00]  # C4, E4, G4
    accompaniment_signal = np.zeros_like(t)
    for freq in chord_freqs:
        accompaniment_signal += 0.2 * np.sin(2 * np.pi * freq * t)
    
    # 混合信号
    mixed_signal = vocal_signal + accompaniment_signal
    
    # 归一化
    mixed_signal = mixed_signal / np.max(np.abs(mixed_signal))
    
    # 保存测试音频
    test_audio_path = test_dir / "test_song.wav"
    sf.write(str(test_audio_path), mixed_signal, sample_rate)
    
    print(f"✓ 测试音频已创建: {test_audio_path}")
    return str(test_audio_path)

def test_track_separation():
    """测试音轨分离功能"""
    print("\n🎵 测试音轨分离功能")
    print("="*50)
    
    # 创建测试音频
    test_audio_path = create_test_audio()
    
    # 初始化处理器
    processor = MusicProcessor()
    
    if not processor.spleeter_loaded:
        print("⚠ Spleeter不可用，测试备用方案")
    
    # 创建输出目录
    output_dir = Path("test_output")
    output_dir.mkdir(exist_ok=True)
    
    try:
        # 音轨分离
        print("开始音轨分离...")
        vocals_path, accompaniment_path = processor.separate_tracks(test_audio_path, str(output_dir))
        
        print(f"✓ 人声轨道: {vocals_path}")
        print(f"✓ 伴奏轨道: {accompaniment_path}")
        
        # 检查文件是否存在
        if Path(vocals_path).exists() and Path(accompaniment_path).exists():
            print("✓ 音轨分离测试通过")
            return True
        else:
            print("✗ 音轨分离失败：输出文件不存在")
            return False
            
    except Exception as e:
        print(f"✗ 音轨分离测试失败: {e}")
        return False

def test_melody_extraction():
    """测试旋律提取功能"""
    print("\n🎵 测试旋律提取功能")
    print("="*50)
    
    # 初始化处理器
    processor = MusicProcessor()
    
    # 创建输出目录
    output_dir = Path("test_output")
    output_dir.mkdir(exist_ok=True)
    
    # 使用测试音频
    test_audio_path = Path("test_audio/test_song.wav")
    
    if not test_audio_path.exists():
        print("⚠ 测试音频不存在，先创建测试音频")
        create_test_audio()
    
    try:
        # 提取人声旋律
        print("提取人声旋律...")
        midi_path = processor.extract_vocal_melody(str(test_audio_path), str(output_dir))
        
        if midi_path and Path(midi_path).exists():
            print(f"✓ 人声MIDI文件: {midi_path}")
            
            # 提取伴奏旋律
            print("提取伴奏旋律...")
            accompaniment_midi_path = processor.extract_accompaniment_melody(str(test_audio_path), str(output_dir))
            
            if accompaniment_midi_path and Path(accompaniment_midi_path).exists():
                print(f"✓ 伴奏MIDI文件: {accompaniment_midi_path}")
                print("✓ 旋律提取测试通过")
                return True
            else:
                print("✗ 伴奏旋律提取失败")
                return False
        else:
            print("✗ 人声旋律提取失败")
            return False
            
    except Exception as e:
        print(f"✗ 旋律提取测试失败: {e}")
        return False

def test_lyrics_recognition():
    """测试歌词识别功能"""
    print("\n🎵 测试歌词识别功能")
    print("="*50)
    
    # 初始化处理器
    processor = MusicProcessor()
    
    # 创建输出目录
    output_dir = Path("test_output")
    output_dir.mkdir(exist_ok=True)
    
    # 使用测试音频
    test_audio_path = Path("test_audio/test_song.wav")
    
    if not test_audio_path.exists():
        print("⚠ 测试音频不存在，先创建测试音频")
        create_test_audio()
    
    try:
        # 歌词识别
        print("识别歌词...")
        lyrics_text = processor.recognize_lyrics(str(test_audio_path), str(output_dir))
        
        if lyrics_text:
            print(f"✓ 识别到的歌词: {lyrics_text[:100]}...")
            
            # 检查歌词文件
            lyrics_path = Path(output_dir) / "lyrics.txt"
            if lyrics_path.exists():
                print(f"✓ 歌词文件: {lyrics_path}")
                print("✓ 歌词识别测试通过")
                return True
            else:
                print("✗ 歌词文件未生成")
                return False
        else:
            print("✗ 歌词识别失败")
            return False
            
    except Exception as e:
        print(f"✗ 歌词识别测试失败: {e}")
        return False

def test_score_generation():
    """测试乐谱生成功能"""
    print("\n🎵 测试乐谱生成功能")
    print("="*50)
    
    # 初始化处理器
    processor = MusicProcessor()
    
    # 创建输出目录
    output_dir = Path("test_output")
    output_dir.mkdir(exist_ok=True)
    
    # 使用测试MIDI文件
    test_midi_path = Path("test_output/vocals.mid")
    
    if not test_midi_path.exists():
        print("⚠ 测试MIDI文件不存在，先运行旋律提取测试")
        if not test_melody_extraction():
            return False
    
    try:
        # 生成简谱
        print("生成简谱...")
        score_path = processor.generate_simplified_score(str(test_midi_path), "测试歌词内容", str(output_dir))
        
        if score_path and Path(score_path).exists():
            print(f"✓ 简谱文件: {score_path}")
            
            # 检查文件内容
            with open(score_path, 'r', encoding='utf-8') as f:
                content = f.read()
                print(f"✓ 简谱内容预览: {content[:200]}...")
            
            print("✓ 乐谱生成测试通过")
            return True
        else:
            print("✗ 简谱生成失败")
            return False
            
    except Exception as e:
        print(f"✗ 乐谱生成测试失败: {e}")
        return False

def main():
    """主测试函数"""
    print("🎵 AI音乐处理工具功能测试")
    print("="*60)
    
    # 运行所有测试
    tests = [
        ("音轨分离", test_track_separation),
        ("旋律提取", test_melody_extraction),
        ("歌词识别", test_lyrics_recognition),
        ("乐谱生成", test_score_generation)
    ]
    
    results = []
    for test_name, test_func in tests:
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"✗ {test_name}测试异常: {e}")
            results.append((test_name, False))
    
    # 输出测试结果
    print("\n" + "="*60)
    print("📊 测试结果汇总")
    print("="*60)
    
    passed = 0
    for test_name, result in results:
        status = "✓ 通过" if result else "✗ 失败"
        print(f"{test_name}: {status}")
        if result:
            passed += 1
    
    print(f"\n总测试数: {len(tests)}")
    print(f"通过数: {passed}")
    print(f"成功率: {passed/len(tests)*100:.1f}%")
    
    if passed == len(tests):
        print("🎉 所有测试通过！系统功能正常。")
    else:
        print("⚠ 部分测试失败，请检查相关功能。")

if __name__ == "__main__":
    main()