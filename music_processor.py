#!/usr/bin/env python3
"""
音乐AI处理工具 - 核心音频处理模块
集成Spleeter音轨分离、Vosk/Whisper歌词识别、旋律提取和乐谱生成功能
"""

import os
import numpy as np
import librosa
import soundfile as sf
from pathlib import Path
import json
import tempfile

class MusicProcessor:
    """音乐处理核心类"""
    
    def __init__(self, sample_rate=22050):
        """初始化音频处理器"""
        self.sample_rate = sample_rate  # 22.05kHz采样率
        self.spleeter_loaded = False
        self.vosk_loaded = False
        self.whisper_loaded = False
        
        # 尝试加载Spleeter
        try:
            from spleeter.separator import Separator
            self.separator = Separator('spleeter:2stems')
            self.spleeter_loaded = True
            print("✓ Spleeter音轨分离器加载成功")
        except ImportError:
            print("⚠ Spleeter未安装，音轨分离功能不可用")
        except Exception as e:
            print(f"⚠ Spleeter加载失败: {e}")
        
        # 尝试加载Vosk
        try:
            import vosk
            # 检查模型是否存在
            zh_model_path = Path("vosk-model/vosk-model-small-zh-cn-0.22")
            en_model_path = Path("vosk-model/vosk-model-small-en-us-0.15")
            
            if zh_model_path.exists():
                self.zh_model = vosk.Model(str(zh_model_path))
                self.vosk_loaded = True
                print("✓ Vosk中文模型加载成功")
            if en_model_path.exists():
                self.en_model = vosk.Model(str(en_model_path))
                self.vosk_loaded = True
                print("✓ Vosk英文模型加载成功")
                
        except ImportError:
            print("⚠ Vosk未安装，歌词识别功能受限")
        except Exception as e:
            print(f"⚠ Vosk加载失败: {e}")
        
        # 尝试加载Whisper
        try:
            import whisper
            self.whisper_model = whisper.load_model("base")
            self.whisper_loaded = True
            print("✓ Whisper语音识别模型加载成功")
        except ImportError:
            print("⚠ Whisper未安装，歌词识别功能受限")
        except Exception as e:
            print(f"⚠ Whisper加载失败: {e}")
    
    def separate_tracks(self, audio_path, output_dir):
        """
        音轨分离 - 将音频分离为人声和伴奏
        
        Args:
            audio_path: 输入音频文件路径
            output_dir: 输出目录
            
        Returns:
            tuple: (人声文件路径, 伴奏文件路径)
        """
        if not self.spleeter_loaded:
            raise Exception("Spleeter音轨分离功能不可用")
        
        try:
            print(f"开始音轨分离: {audio_path}")
            
            # 使用Spleeter分离音轨
            self.separator.separate_to_file(audio_path, output_dir)
            
            # 获取输出文件路径
            base_name = Path(audio_path).stem
            vocals_path = Path(output_dir) / base_name / "vocals.wav"
            accompaniment_path = Path(output_dir) / base_name / "accompaniment.wav"
            
            # 重命名文件到会话目录
            final_vocals_path = Path(output_dir) / "vocals.wav"
            final_accompaniment_path = Path(output_dir) / "accompaniment.wav"
            
            if vocals_path.exists():
                vocals_path.rename(final_vocals_path)
            if accompaniment_path.exists():
                accompaniment_path.rename(final_accompaniment_path)
            
            # 清理临时目录
            temp_dir = Path(output_dir) / base_name
            if temp_dir.exists():
                import shutil
                shutil.rmtree(temp_dir)
            
            print("✓ 音轨分离完成")
            return str(final_vocals_path), str(final_accompaniment_path)
            
        except Exception as e:
            print(f"音轨分离失败: {e}")
            # 备用方案：使用librosa进行简单的音轨分离
            return self._fallback_separate_tracks(audio_path, output_dir)
    
    def _fallback_separate_tracks(self, audio_path, output_dir):
        """备用音轨分离方案"""
        try:
            print("使用备用音轨分离方案...")
            
            # 加载音频
            y, sr = librosa.load(audio_path, sr=self.sample_rate)
            
            # 简单的音轨分离：使用谐波和打击乐分离
            y_harmonic, y_percussive = librosa.effects.hpss(y)
            
            # 保存分离结果
            vocals_path = Path(output_dir) / "vocals.wav"
            accompaniment_path = Path(output_dir) / "accompaniment.wav"
            
            sf.write(str(vocals_path), y_harmonic, sr)
            sf.write(str(accompaniment_path), y_percussive, sr)
            
            print("✓ 备用音轨分离完成")
            return str(vocals_path), str(accompaniment_path)
            
        except Exception as e:
            raise Exception(f"备用音轨分离失败: {e}")
    
    def extract_vocal_melody(self, vocals_path, output_dir):
        """
        提取人声旋律并生成MIDI文件
        
        Args:
            vocals_path: 人声音频文件路径
            output_dir: 输出目录
            
        Returns:
            str: MIDI文件路径
        """
        try:
            print("提取人声旋律...")
            
            # 加载人声音频
            y, sr = librosa.load(vocals_path, sr=self.sample_rate)
            
            # 改进的音高提取参数
            f0, voiced_flag, voiced_probs = librosa.pyin(
                y, 
                fmin=librosa.note_to_hz('C3'),  # 提高最低音高范围（更适合人声）
                fmax=librosa.note_to_hz('C6'),  # 降低最高音高范围
                sr=sr,
                frame_length=2048,  # 增加帧长度提高精度
                hop_length=512      # 减小跳跃长度提高时间分辨率
            )
            
            # 过滤无效音高值并平滑处理
            if f0 is not None:
                # 替换NaN值为0
                f0 = np.nan_to_num(f0, nan=0.0)
                
                # 应用简单的平滑滤波
                from scipy import signal
                if len(f0) > 3:
                    # 使用中值滤波去除异常值
                    f0 = signal.medfilt(f0, kernel_size=3)
            
            # 提取节拍
            tempo, beat_frames = librosa.beat.beat_track(y=y, sr=sr)
            beat_times = librosa.frames_to_time(beat_frames, sr=sr)
            
            # 生成MIDI文件
            midi_path = self._create_midi_from_pitch(f0, tempo, beat_times, output_dir, "vocals")
            
            print("✓ 人声旋律提取完成")
            return midi_path
            
        except Exception as e:
            print(f"人声旋律提取失败: {e}")
            return None
    
    def extract_accompaniment_melody(self, accompaniment_path, output_dir):
        """
        提取伴奏主旋律
        
        Args:
            accompaniment_path: 伴奏音频文件路径
            output_dir: 输出目录
            
        Returns:
            str: MIDI文件路径
        """
        try:
            print("提取伴奏主旋律...")
            
            # 加载伴奏音频
            y, sr = librosa.load(accompaniment_path, sr=self.sample_rate)
            
            # 改进的旋律提取方法：使用谐波和打击乐分离
            y_harmonic, y_percussive = librosa.effects.hpss(y)
            
            # 对谐波部分使用基频提取
            f0, voiced_flag, voiced_probs = librosa.pyin(
                y_harmonic, 
                fmin=librosa.note_to_hz('C3'),  # 提高最低音高范围
                fmax=librosa.note_to_hz('C6'),  # 降低最高音高范围
                sr=sr
            )
            
            # 过滤无效音高值
            if f0 is not None:
                valid_f0 = f0[~np.isnan(f0)]
                if len(valid_f0) > 0:
                    # 使用实际提取的音高
                    f0 = valid_f0
                else:
                    # 备用方案：使用频谱质心
                    print("基频提取失败，使用备用方案...")
                    spectral_centroids = librosa.feature.spectral_centroid(y=y_harmonic, sr=sr)[0]
                    f0 = self._spectral_centroid_to_pitch(spectral_centroids)
            else:
                # 备用方案：使用频谱质心
                print("基频提取失败，使用备用方案...")
                spectral_centroids = librosa.feature.spectral_centroid(y=y_harmonic, sr=sr)[0]
                f0 = self._spectral_centroid_to_pitch(spectral_centroids)
            
            # 提取节拍
            tempo, beat_frames = librosa.beat.beat_track(y=y, sr=sr)
            beat_times = librosa.frames_to_time(beat_frames, sr=sr)
            
            # 生成MIDI文件
            midi_path = self._create_midi_from_pitch(f0, tempo, beat_times, output_dir, "accompaniment")
            
            print("✓ 伴奏旋律提取完成")
            return midi_path
            
        except Exception as e:
            print(f"伴奏旋律提取失败: {e}")
            return None
    
    def recognize_lyrics(self, vocals_path, output_dir):
        """
        歌词识别 - 使用Vosk和Whisper进行语音识别
        
        Args:
            vocals_path: 人声音频文件路径
            output_dir: 输出目录
            
        Returns:
            str: 识别出的歌词文本
        """
        lyrics_text = ""
        
        # 优先使用Whisper（精度更高）
        if self.whisper_loaded:
            try:
                print("使用Whisper识别歌词...")
                result = self.whisper_model.transcribe(vocals_path)
                lyrics_text = result["text"].strip()
                
                if lyrics_text:
                    print("✓ Whisper歌词识别完成")
                    
                    # 保存歌词文件
                    lyrics_path = Path(output_dir) / "lyrics.txt"
                    with open(lyrics_path, 'w', encoding='utf-8') as f:
                        f.write(lyrics_text)
                    
                    return lyrics_text
                    
            except Exception as e:
                print(f"Whisper识别失败: {e}")
        
        # 备用方案：使用Vosk
        if self.vosk_loaded and not lyrics_text:
            try:
                print("使用Vosk识别歌词...")
                lyrics_text = self._recognize_with_vosk(vocals_path)
                
                if lyrics_text:
                    print("✓ Vosk歌词识别完成")
                    
                    # 保存歌词文件
                    lyrics_path = Path(output_dir) / "lyrics.txt"
                    with open(lyrics_path, 'w', encoding='utf-8') as f:
                        f.write(lyrics_text)
                    
                    return lyrics_text
                    
            except Exception as e:
                print(f"Vosk识别失败: {e}")
        
        # 最终备用方案：音频特征分析
        if not lyrics_text:
            print("使用音频特征分析生成占位歌词...")
            lyrics_text = self._analyze_audio_features(vocals_path)
            
            # 保存歌词文件
            lyrics_path = Path(output_dir) / "lyrics.txt"
            with open(lyrics_path, 'w', encoding='utf-8') as f:
                f.write(lyrics_text)
        
        return lyrics_text
    
    def _recognize_with_vosk(self, audio_path):
        """使用Vosk进行语音识别"""
        import wave
        import json
        import vosk
        
        # 转换音频格式为WAV
        with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as temp_file:
            temp_path = temp_file.name
        
        try:
            # 使用ffmpeg转换音频（需要安装ffmpeg）
            import subprocess
            subprocess.run([
                'ffmpeg', '-i', audio_path, '-ar', '16000', '-ac', '1', 
                '-f', 'wav', temp_path
            ], capture_output=True)
            
            # 读取WAV文件
            wf = wave.open(temp_path, 'rb')
            
            # 创建识别器（尝试中文和英文）
            recognizer_zh = vosk.KaldiRecognizer(self.zh_model, wf.getframerate())
            recognizer_en = vosk.KaldiRecognizer(self.en_model, wf.getframerate())
            
            results = []
            
            # 尝试中文识别
            data = wf.readframes(4000)
            while len(data) > 0:
                if recognizer_zh.AcceptWaveform(data):
                    result = json.loads(recognizer_zh.Result())
                    if result.get('text'):
                        results.append(result['text'])
                data = wf.readframes(4000)
            
            # 如果中文识别结果不好，尝试英文
            if not results or len(''.join(results)) < 10:
                wf.rewind()
                data = wf.readframes(4000)
                while len(data) > 0:
                    if recognizer_en.AcceptWaveform(data):
                        result = json.loads(recognizer_en.Result())
                        if result.get('text'):
                            results.append(result['text'])
                    data = wf.readframes(4000)
            
            wf.close()
            
            return ' '.join(results)
            
        except Exception as e:
            print(f"Vosk识别错误: {e}")
            return ""
        finally:
            # 清理临时文件
            if os.path.exists(temp_path):
                os.unlink(temp_path)
    
    def _analyze_audio_features(self, audio_path):
        """音频特征分析生成占位歌词"""
        try:
            y, sr = librosa.load(audio_path, sr=self.sample_rate)
            
            # 提取音频特征
            tempo, beat_frames = librosa.beat.beat_track(y=y, sr=sr)
            beat_times = librosa.frames_to_time(beat_frames, sr=sr)
            
            # 根据节拍生成简单的占位歌词
            lyrics_lines = []
            for i, beat_time in enumerate(beat_times[:16]):  # 只取前16个节拍
                line = f"[节拍 {i+1}] 啦啦啦 啦啦啦"
                lyrics_lines.append(line)
            
            lyrics_text = "\n".join(lyrics_lines)
            lyrics_text += "\n\n[提示：未能识别具体歌词，以上为根据节拍生成的占位文本]"
            
            return lyrics_text
            
        except Exception as e:
            return "[音频特征分析失败，无法生成歌词]"
    
    def generate_simplified_score(self, midi_path, lyrics_text, output_dir):
        """
        生成带歌词的简谱
        
        Args:
            midi_path: MIDI文件路径
            lyrics_text: 歌词文本
            output_dir: 输出目录
            
        Returns:
            str: 简谱文件路径
        """
        try:
            if not midi_path or not os.path.exists(midi_path):
                print("MIDI文件不存在，跳过简谱生成")
                return None
            
            print("生成简谱...")
            
            # 生成简谱
            score_path = self._create_simplified_score(midi_path, lyrics_text, output_dir)
            
            # 生成MusicXML
            musicxml_path = self._convert_midi_to_musicxml(midi_path, output_dir)
            
            print("✓ 简谱生成完成")
            return str(score_path)
            
        except Exception as e:
            print(f"简谱生成失败: {e}")
            return None
    
    def _create_simplified_score(self, midi_path, lyrics_text, output_dir):
        """创建简化的简谱"""
        try:
            import pretty_midi
            
            # 加载MIDI文件
            midi_data = pretty_midi.PrettyMIDI(midi_path)
            
            # 提取音符信息
            notes = []
            for instrument in midi_data.instruments:
                for note in instrument.notes:
                    notes.append({
                        'pitch': note.pitch,
                        'start': note.start,
                        'end': note.end,
                        'velocity': note.velocity
                    })
            
            # 按开始时间排序
            notes.sort(key=lambda x: x['start'])
            
            # 生成简谱
            score_lines = ["🎵 简谱生成结果\n", "="*60, "\n"]
            
            # 正确的简谱音符映射（考虑八度信息）
            def pitch_to_jianpu(pitch):
                """将MIDI音高转换为简谱表示"""
                # MIDI音高到音名的映射
                note_names = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']
                
                # 计算音高对应的音名和八度
                note_index = pitch % 12
                octave = pitch // 12 - 1
                
                # 简谱音符映射（C大调）
                jianpu_map = {
                    'C': '1', 'C#': '1#', 'D': '2', 'D#': '2#', 
                    'E': '3', 'F': '4', 'F#': '4#', 'G': '5', 
                    'G#': '5#', 'A': '6', 'A#': '6#', 'B': '7'
                }
                
                note_name = jianpu_map[note_names[note_index]]
                
                # 添加八度标记（高八度加点，低八点加下划线）
                if octave >= 5:  # 高八度
                    return f"{note_name}·"
                elif octave <= 3:  # 低八度
                    return f"{note_name}_"
                else:  # 中音区
                    return note_name
            
            # 生成简谱行
            current_line = []
            for i, note in enumerate(notes[:64]):  # 只显示前64个音符
                pitch = note['pitch']
                note_name = pitch_to_jianpu(pitch)
                duration = note['end'] - note['start']
                
                # 简谱表示
                if duration > 1.0:
                    note_str = f"{note_name}---"  # 长音符
                elif duration > 0.5:
                    note_str = f"{note_name}-"   # 中长音符
                else:
                    note_str = note_name          # 短音符
                
                current_line.append(note_str)
                
                # 每8个音符换行
                if len(current_line) >= 8:
                    score_lines.append("  ".join(current_line))
                    current_line = []
            
            # 添加剩余音符
            if current_line:
                score_lines.append("  ".join(current_line))
            
            # 添加歌词
            if lyrics_text:
                score_lines.extend(["\n", "🎤 歌词:", "-"*30])
                lyrics_lines = lyrics_text.split('\n')
                for i, line in enumerate(lyrics_lines[:12]):  # 只显示前12行歌词
                    if line.strip():
                        score_lines.append(f"{i+1}. {line}")
            
            score_lines.extend(["\n", "="*60])
            score_lines.append("\n💡 提示：此为简化版简谱，专业乐谱建议使用专业软件打开MIDI文件")
            
            # 保存简谱文件
            score_path = Path(output_dir) / "simplified_score.txt"
            with open(score_path, 'w', encoding='utf-8') as f:
                f.write("\n".join(score_lines))
            
            return str(score_path)
            
        except Exception as e:
            print(f"简谱生成错误: {e}")
            # 创建错误占位文件
            score_path = Path(output_dir) / "simplified_score.txt"
            with open(score_path, 'w', encoding='utf-8') as f:
                f.write("简谱生成失败，请检查MIDI文件")
            return str(score_path)
    
    def _convert_midi_to_musicxml(self, midi_path, output_dir):
        """将MIDI文件转换为MusicXML格式"""
        try:
            # 检查是否安装了music21
            import music21
            
            print("转换MIDI到MusicXML...")
            
            # 加载MIDI文件
            midi_stream = music21.converter.parse(midi_path)
            
            # 转换为MusicXML
            musicxml_path = Path(output_dir) / f"{Path(midi_path).stem}.musicxml"
            midi_stream.write('musicxml', fp=str(musicxml_path))
            
            print("✓ MusicXML转换完成")
            return str(musicxml_path)
            
        except ImportError:
            print("⚠ music21未安装，跳过MusicXML转换")
            return None
        except Exception as e:
            print(f"MusicXML转换失败: {e}")
            return None
    
    def _create_midi_from_pitch(self, f0, tempo, beat_times, output_dir, track_name):
        """从音高数据创建MIDI文件"""
        try:
            import pretty_midi
            
            # 创建MIDI对象
            midi_data = pretty_midi.PrettyMIDI()
            
            # 创建乐器轨道
            instrument = pretty_midi.Instrument(program=0)  # 钢琴
            
            # 过滤掉无效的音高值
            valid_f0 = f0[~np.isnan(f0)]
            if len(valid_f0) == 0:
                return None
            
            # 确保音高值在有效范围内（0-127）
            valid_f0 = np.clip(valid_f0, 0, 127)
            
            # 改进的音符生成逻辑
            note_duration = 0.5  # 每个音符持续0.5秒
            
            for i, pitch in enumerate(valid_f0[:128]):  # 增加音符数量到128个
                if pitch > 0:  # 有效的音高值
                    # 添加随机变化使音符更自然
                    import random
                    
                    # 随机化音符时长（0.3-0.7秒）
                    duration_variation = random.uniform(0.3, 0.7)
                    
                    # 随机化音符开始时间（基于节拍）
                    if len(beat_times) > 0:
                        beat_idx = i % len(beat_times)
                        start_time = beat_times[beat_idx] + random.uniform(0, 0.2)
                    else:
                        start_time = i * note_duration
                    
                    end_time = start_time + duration_variation
                    
                    # 确保音高是整数且在有效范围内
                    midi_pitch = int(round(pitch))
                    midi_pitch = max(0, min(127, midi_pitch))  # 确保在0-127范围内
                    
                    # 添加随机音高微调（±1个半音）
                    pitch_variation = random.randint(-1, 1)
                    midi_pitch = max(0, min(127, midi_pitch + pitch_variation))
                    
                    # 随机化音量（80-120）
                    velocity = random.randint(80, 120)
                    
                    # 创建音符
                    note = pretty_midi.Note(
                        velocity=velocity,
                        pitch=midi_pitch,
                        start=start_time,
                        end=end_time
                    )
                    instrument.notes.append(note)
            
            # 添加乐器到MIDI数据
            midi_data.instruments.append(instrument)
            
            # 设置速度
            if tempo > 0:
                midi_data._tick_scaling = 500000 / tempo
            
            # 保存MIDI文件
            midi_path = Path(output_dir) / f"{track_name}.mid"
            midi_data.write(str(midi_path))
            
            return str(midi_path)
            
        except Exception as e:
            print(f"MIDI生成失败: {e}")
            return None
    
    def _spectral_centroid_to_pitch(self, spectral_centroids):
        """将频谱质心映射到音高"""
        # 简单的映射函数
        min_centroid = np.min(spectral_centroids)
        max_centroid = np.max(spectral_centroids)
        
        # 将频谱质心映射到MIDI音高范围 (48-84, 对应C3-C6)
        if max_centroid > min_centroid:
            normalized = (spectral_centroids - min_centroid) / (max_centroid - min_centroid)
            pitches = normalized * 36 + 48  # 映射到48-84范围
        else:
            pitches = np.full_like(spectral_centroids, 60)  # 默认为C4
        
        return pitches

# 工具函数
def check_dependencies():
    """检查必要的依赖是否安装"""
    dependencies = [
        ('numpy', 'np'),
        ('librosa', 'librosa'),
        ('soundfile', 'sf'),
        ('pretty_midi', 'pretty_midi')
    ]
    
    missing = []
    for package, import_name in dependencies:
        try:
            __import__(import_name)
            print(f"✓ {package}")
        except ImportError:
            missing.append(package)
            print(f"✗ {package}")
    
    return missing

if __name__ == "__main__":
    # 测试依赖检查
    print("检查依赖...")
    missing = check_dependencies()
    
    if missing:
        print(f"\n缺少依赖: {', '.join(missing)}")
        print("请运行: pip install -r requirements.txt")
    else:
        print("\n所有依赖已安装!")
    
    # 测试音频处理器
    print("\n初始化音频处理器...")
    processor = MusicProcessor()
    print("音频处理器初始化完成!")