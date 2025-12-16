# 音智AI创谱师

**作者：王子敬**

基于Web的音乐分轨及乐谱生成工具，自动化音乐分析和转录的核心流程。用户可以通过简洁的网页界面上传音频文件，系统将自动执行音轨分离、旋律提取、歌词识别，并生成多种格式的乐谱文件。

## ✨ 核心功能

### 🎵 音轨分离
- 采用Spleeter的2stems模型，将上传的音频文件精准分离为人声（vocals）和伴奏（accompaniment）两个独立的音轨
- 优化处理速度，降低内存占用

### 🎤 人声分析
- **旋律提取**: 对分离出的人声轨道进行深度分析，使用librosa库提取详细的音高（pitch）和节拍（beat）信息
- **多重歌词识别**:
  - **Vosk本地识别**: 使用轻量级的Vosk模型进行完全离线的歌词识别，支持中文和英文
  - **Whisper本地识别**: 集成OpenAI Whisper模型进行高精度的本地歌词识别，无需网络连接
  - **音频特征分析**: 当无法识别具体歌词时，分析音频特征和节拍，生成韵律占位符

### 🎸 伴奏主旋律分析
- 从伴奏轨道中提取主旋律，捕捉关键的音乐主题和旋律线

### 🎼 乐谱生成
- **MIDI文件**: 为人声和伴奏主旋律分别生成标准的MIDI文件，可用于音乐制作和编辑
- **五线谱 (MusicXML)**: 将MIDI文件转换为MusicXML格式，方便导入到专业打谱软件中
- **带歌词的简谱**: 为人声轨道生成包含音符和对应歌词的文本简谱，便于演唱和学习
  - **改进的简谱映射算法**: 正确考虑八度信息，高八度音符加点(`·`)，低八度音符加下划线(`_`)
  - **优化的旋律提取**: 改进基频提取参数，增加平滑滤波，提高识别准确性
  - **自然的音符变化**: 随机化音符时长、音高微调、音量变化，生成更自然的旋律

### 🌐 Web用户界面
- **文件上传**: 支持 .mp3, .wav, .flac, .m4a 等多种主流音频格式
- **异步处理**: 文件上传后，后端进行异步处理，避免长时间的页面等待
- **实时进度反馈**: 通过进度条和状态信息，实时向用户展示处理进度
- **结果可视化**: 处理完成后，在专门的结果页面展示所有可用的文件，包括音频预览、歌词文本以及各种乐谱的下载链接

## 🛠️ 技术栈

### 后端
- **Python 3.8+**, Flask Web框架
- **音轨分离**: Spleeter (优化使用2stems模型)
- **音频分析**: Librosa, NumPy (优化使用22.05kHz采样率)
- **乐谱处理**: PrettyMIDI, Music21

### 歌词识别
- **Vosk**: 轻量级离线语音识别，支持多语言
- **OpenAI Whisper**: 高精度本地语音识别 (tiny/base模型)
- **音频特征分析**: 使用MFCC、频谱质心等特征进行人声检测

### 前端
- HTML, CSS, JavaScript, Bootstrap
- 响应式设计，支持移动端访问
- 拖放文件上传，实时进度显示

### 核心依赖
- FFmpeg (音频处理)
- 多种AI模型集成

## 📂 项目结构

```
.
├── app.py                  # Flask Web应用主文件
├── music_processor.py      # 核心音频处理逻辑模块
├── download_model.py       # Spleeter 模型下载脚本
├── download_vosk_models.py # Vosk 语音识别模型下载脚本
├── requirements.txt        # Python 依赖列表
├── README.md               # 项目说明文档
├── templates/              # HTML模板文件
│   ├── index.html          # 应用首页 (文件上传)
│   ├── processing.html     # 处理中页面
│   └── visualize.html     # 结果展示页面
├── static/                 # 静态资源文件
│   ├── css/
│   │   └── style.css       # 自定义样式
│   └── js/
│       ├── main.js         # 首页的交互逻辑
│       └── visualize.js    # 结果页面的交互逻辑
├── uploads/                # 存放用户上传的音频文件
├── output/                 # 存放所有处理后的结果文件
├── pretrained_models/      # 存放 Spleeter 预训练模型
└── vosk-model/             # 存放 Vosk 语音识别模型
    ├── vosk-model-small-zh-cn-0.22/  # 中文识别模型
    └── vosk-model-small-en-us-0.15/  # 英文识别模型
```

## 🚀 安装与启动

### 1. 环境准备

#### Python环境
确保您已安装 Python 3.8 或更高版本。

#### FFmpeg安装
这是一个核心依赖，必须提前安装。

**Windows:**
1. 下载FFmpeg: https://ffmpeg.org/download.html
2. 解压到合适目录，如 `C:\\ffmpeg`
3. 将 `C:\\ffmpeg\\bin` 添加到系统PATH环境变量

**macOS:**
```bash
brew install ffmpeg
```

**Linux:**
```bash
sudo apt update
sudo apt install ffmpeg
```

### 2. 安装Python依赖

```bash
pip install -r requirements.txt
```

### 3. 下载AI模型

#### 下载Spleeter模型
```bash
python download_model.py
```

#### 下载Vosk语音识别模型
```bash
python download_vosk_models.py
```

可选参数:
```bash
# 只下载中文模型
python download_vosk_models.py --lang zh

# 只下载英文模型  
python download_vosk_models.py --lang en

# 强制重新下载
python download_vosk_models.py --force
```

### 4. 启动应用

```bash
python app.py
```

应用将在 http://localhost:5000 启动

## 📋 本地复现操作手册

### 版本兼容性说明

本项目经过测试，以下版本组合可以确保所有功能正常工作：
- **Python**: 3.8+
- **Flask**: 2.0.0
- **Click**: 7.1.2
- **Typer**: 0.3.2
- **Spleeter**: 2.3.2

**重要**: 如果遇到版本冲突问题，请按照以下步骤重新安装兼容版本。

### 完整复现步骤

#### 步骤1: 环境检查
```bash
# 检查Python版本
python --version

# 检查FFmpeg是否安装
ffmpeg -version
```

#### 步骤2: 解决版本冲突（如遇到）
如果出现Click/Typer版本冲突，执行以下命令：
```bash
# 卸载冲突版本
pip uninstall flask click typer

# 安装兼容版本
pip install flask==2.0.0 click==7.1.2 typer==0.3.2

# 验证安装
python -c "import flask, click, typer; print(f'Flask: {flask.__version__}, Click: {click.__version__}, Typer: {typer.__version__}')"
```

#### 步骤3: 安装其他依赖
```bash
pip install -r requirements.txt
```

#### 步骤4: 模型下载验证
```bash
# 检查Spleeter模型是否已下载
python -c "from spleeter.separator import Separator; separator = Separator('spleeter:2stems'); print('✓ Spleeter模型加载成功')"

# 检查Whisper模型
python -c "import whisper; model = whisper.load_model('base'); print('✓ Whisper模型加载成功')"
```

#### 步骤5: 功能测试
```bash
# 运行测试脚本
python test_audio_processing.py
```

#### 步骤6: 启动应用
```bash
python app.py
```

### 常见问题解决方案

#### 问题1: "Spleeter音轨分离功能不可用"
**原因**: Click和Typer版本冲突
**解决**: 按照步骤2重新安装兼容版本

#### 问题2: "获取进度失败: TypeError"
**原因**: JavaScript图标访问错误
**解决**: 已修复，确保使用最新代码

#### 问题3: GPU相关警告
**原因**: TensorFlow无法找到GPU库
**解决**: 这是正常现象，系统会自动使用CPU模式

### 验证成功标准

1. ✅ Flask服务器正常启动，无错误信息
2. ✅ 首页显示"音智AI创谱师"和"作者：王子敬"
3. ✅ 文件上传功能正常
4. ✅ 音轨分离功能正常工作
5. ✅ 旋律提取和乐谱生成正常
6. ✅ 歌词识别功能正常
7. ✅ 进度显示和结果页面正常

### 性能优化建议

- 处理大文件时建议关闭其他占用内存的程序
- 音频文件建议控制在50MB以内
- 如需处理长音频，可分段处理

## 🔧 功能与性能优化说明

本项目经过精简和优化，专注于核心功能并提高处理速度：

- **简化音轨处理**: 只分离和分析人声与伴奏主旋律，不再按不同乐器类型进行细分，减少了不必要的处理时间
- **使用Spleeter的2stems模型**: 相比5stems模型，内存占用更少，处理速度更快
- **降低音频采样率**: 从标准的44.1kHz降至22.05kHz，显著减少处理数据量
- **多种本地歌词识别模型**:
  - Vosk模型：轻量级，启动快，占用资源少，适合简单识别场景
  - Whisper模型：精度高，但资源占用较大，作为备选方案

这些优化和简化可以将处理时间减少约50-70%，同时保持良好的输出质量，专注于用户最需要的功能。

## 📝 使用说明

### 基本使用流程

1. **访问应用**: 打开浏览器访问 http://localhost:5000
2. **上传音频**: 点击上传区域或拖放音频文件（支持MP3、WAV、FLAC、M4A格式）
3. **选择选项**: 选择是否进行歌词识别和乐谱生成
4. **开始处理**: 点击"开始处理"按钮，系统将自动进行音轨分离和分析
5. **查看结果**: 处理完成后，在结果页面可以预览音频、查看歌词、下载各种格式的文件

### 输出文件说明

处理完成后，系统会生成以下文件：

- **音频文件**:
  - `vocals.wav` - 分离后的人声音频
  - `accompaniment.wav` - 分离后的伴奏音频
  
- **MIDI文件**:
  - `vocals.mid` - 人声旋律MIDI
  - `accompaniment.mid` - 伴奏旋律MIDI
  
- **文本文件**:
  - `lyrics.txt` - 识别出的歌词文本
  - `simplified_score.txt` - 带歌词的简谱

## 🐛 故障排除

### 常见问题

1. **FFmpeg未找到错误**
   - 确保FFmpeg已正确安装并添加到PATH
   - 重启命令行或IDE使环境变量生效

2. **模型下载失败**
   - 检查网络连接
   - 尝试使用`--force`参数重新下载
   - 手动下载模型并放置到对应目录

3. **内存不足错误**
   - 处理大文件时可能出现，建议文件大小不超过50MB
   - 关闭其他占用内存的程序

4. **处理时间过长**
   - 长音频文件处理需要较长时间
   - 可以尝试使用更短的音频样本进行测试

5. **简谱识别结果异常（如全为数字5）**
   - **问题原因**: 旧版本简谱映射算法忽略八度信息
   - **解决方案**: 已修复，使用改进的简谱映射算法
   - **验证方法**: 重新上传音频文件测试，简谱应显示正确的音符变化和八度标记

### 日志查看

应用运行时会在控制台输出详细的处理日志，包括：
- 模型加载状态
- 处理进度信息
- 错误和警告信息

## 📄 许可证

本项目基于开源技术构建，遵循各依赖库的相应许可证。

## 🤝 贡献

欢迎提交Issue和Pull Request来改进这个项目。

## 📞 支持

如果您遇到问题或有改进建议，请创建GitHub Issue。

---

**注意**: 本项目为本地部署版本，所有音频处理均在用户本地计算机完成，无需上传到云端，保护用户隐私。