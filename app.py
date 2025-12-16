#!/usr/bin/env python3
"""
音乐AI处理工具 - Flask Web应用
基于Spleeter、Vosk、Whisper等技术的音乐分轨和乐谱生成工具
"""

import os
import uuid
import json
import threading
from datetime import datetime
from flask import Flask, request, render_template, jsonify, send_file, session, redirect, url_for
from werkzeug.utils import secure_filename
from music_processor import MusicProcessor

# 创建Flask应用
app = Flask(__name__)
app.secret_key = 'musicai-secret-key-2024'
app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024  # 50MB文件大小限制

# 创建必要的目录
UPLOAD_FOLDER = 'static/uploads'
OUTPUT_FOLDER = 'static/output'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(OUTPUT_FOLDER, exist_ok=True)

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# 全局变量存储处理状态
processing_status = {}

# 允许的文件扩展名
ALLOWED_EXTENSIONS = {'mp3', 'wav', 'flac', 'm4a', 'aac'}

def allowed_file(filename):
    """检查文件扩展名是否允许"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/')
def index():
    """主页 - 文件上传页面"""
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_file():
    """处理文件上传"""
    try:
        # 检查文件是否存在
        if 'audioFile' not in request.files:
            return jsonify({'success': False, 'error': '没有选择文件'}), 400
        
        file = request.files['audioFile']
        if file.filename == '':
            return jsonify({'success': False, 'error': '没有选择文件'}), 400
        
        # 检查文件类型
        if not allowed_file(file.filename):
            return jsonify({'success': False, 'error': '不支持的文件格式'}), 400
        
        # 生成唯一会话ID
        session_id = str(uuid.uuid4())
        session['session_id'] = session_id
        
        # 创建会话输出目录
        session_output_dir = os.path.join(OUTPUT_FOLDER, session_id)
        os.makedirs(session_output_dir, exist_ok=True)
        
        # 保存上传的文件
        original_filename = secure_filename(file.filename)
        file_path = os.path.join(UPLOAD_FOLDER, f"{session_id}_{original_filename}")
        file.save(file_path)
        
        # 获取处理选项
        lyrics_recognition = request.form.get('lyricsRecognition', 'true') == 'true'
        score_generation = request.form.get('scoreGeneration', 'true') == 'true'
        
        # 初始化处理状态
        processing_status[session_id] = {
            'status': 'processing',
            'progress': 0,
            'message': '开始处理...',
            'start_time': datetime.now().isoformat(),
            'original_filename': original_filename,
            'file_path': file_path,
            'output_dir': session_output_dir,
            'lyrics_recognition': lyrics_recognition,
            'score_generation': score_generation
        }
        
        # 在后台线程中处理音频
        thread = threading.Thread(
            target=process_audio_background,
            args=(session_id, file_path, session_output_dir, lyrics_recognition, score_generation)
        )
        thread.daemon = True
        thread.start()
        
        return jsonify({
            'success': True,
            'session_id': session_id,
            'message': '文件上传成功，开始处理...'
        })
        
    except Exception as e:
        print(f"上传错误: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/progress/<session_id>')
def get_progress(session_id):
    """获取处理进度"""
    if session_id in processing_status:
        status = processing_status[session_id]
        return jsonify({
            'status': status['status'],
            'progress': status['progress'],
            'message': status['message']
        })
    else:
        return jsonify({'error': '会话不存在'}), 404

@app.route('/visualize/<session_id>')
def visualize_results(session_id):
    """显示处理结果"""
    if session_id not in processing_status:
        return redirect('/')
    
    status = processing_status[session_id]
    if status['status'] != 'completed':
        return render_template('processing.html', session_id=session_id)
    
    # 读取歌词文本
    lyrics_path = os.path.join(status['output_dir'], 'lyrics.txt')
    lyrics_text = ""
    if os.path.exists(lyrics_path):
        with open(lyrics_path, 'r', encoding='utf-8') as f:
            lyrics_text = f.read()
    
    return render_template('visualize.html',
                         session_id=session_id,
                         original_filename=status['original_filename'],
                         lyrics_text=lyrics_text)

@app.route('/download/<path:filename>')
def download_file(filename):
    """下载处理结果文件"""
    file_path = os.path.join(OUTPUT_FOLDER, filename)
    
    if not os.path.exists(file_path):
        return "文件不存在", 404
    
    # 安全检查，防止目录遍历攻击
    if '..' in filename or filename.startswith('/'):
        return "无效的文件路径", 400
    
    return send_file(file_path, as_attachment=True)

@app.route('/api/status')
def api_status():
    """API状态检查"""
    return jsonify({
        'status': 'running',
        'version': '1.0.0',
        'timestamp': datetime.now().isoformat()
    })

def process_audio_background(session_id, file_path, output_dir, lyrics_recognition, score_generation):
    """后台处理音频"""
    try:
        # 更新处理状态
        processing_status[session_id].update({
            'progress': 10,
            'message': '初始化音频处理器...'
        })
        
        # 初始化音乐处理器
        processor = MusicProcessor()
        
        # 音轨分离
        processing_status[session_id].update({
            'progress': 20,
            'message': '正在进行音轨分离...'
        })
        
        vocals_path, accompaniment_path = processor.separate_tracks(file_path, output_dir)
        
        # 旋律提取
        processing_status[session_id].update({
            'progress': 50,
            'message': '提取旋律信息...'
        })
        
        vocals_midi_path = None
        accompaniment_midi_path = None
        
        if score_generation:
            vocals_midi_path = processor.extract_vocal_melody(vocals_path, output_dir)
            accompaniment_midi_path = processor.extract_accompaniment_melody(accompaniment_path, output_dir)
        
        # 歌词识别
        lyrics_text = ""
        if lyrics_recognition:
            processing_status[session_id].update({
                'progress': 70,
                'message': '识别歌词...'
            })
            
            lyrics_text = processor.recognize_lyrics(vocals_path, output_dir)
        
        # 生成简谱和MusicXML
        if score_generation:
            processing_status[session_id].update({
                'progress': 85,
                'message': '生成乐谱...'
            })
            
            # 为人声生成简谱和MusicXML
            if vocals_midi_path:
                processor.generate_simplified_score(vocals_midi_path, lyrics_text, output_dir)
            
            # 为伴奏生成MusicXML
            if accompaniment_midi_path:
                processor._convert_midi_to_musicxml(accompaniment_midi_path, output_dir)
        
        # 完成处理
        processing_status[session_id].update({
            'status': 'completed',
            'progress': 100,
            'message': '处理完成！',
            'end_time': datetime.now().isoformat(),
            'vocals_path': vocals_path,
            'accompaniment_path': accompaniment_path,
            'vocals_midi_path': vocals_midi_path,
            'accompaniment_midi_path': accompaniment_midi_path,
            'lyrics_text': lyrics_text
        })
        
        print(f"处理完成: {session_id}")
        
    except Exception as e:
        print(f"处理错误: {e}")
        processing_status[session_id].update({
            'status': 'error',
            'message': f'处理失败: {str(e)}'
        })

# 错误处理
@app.errorhandler(413)
def too_large(e):
    return jsonify({'success': False, 'error': '文件太大，最大支持50MB'}), 413

@app.errorhandler(500)
def internal_error(e):
    return jsonify({'success': False, 'error': '服务器内部错误'}), 500

@app.errorhandler(404)
def not_found(e):
    return jsonify({'success': False, 'error': '页面不存在'}), 404

if __name__ == '__main__':
    print("=" * 50)
    print("🎵 音乐AI处理工具")
    print("版本: 1.0.0")
    print("功能: 音轨分离、旋律提取、歌词识别、乐谱生成")
    print("=" * 50)
    
    # 检查必要的目录
    required_dirs = ['templates', 'static/css', 'static/js', 'static/uploads', 'static/output']
    for dir_path in required_dirs:
        os.makedirs(dir_path, exist_ok=True)
    
    # 启动Flask应用
    app.run(
        host='0.0.0.0',
        port=5000,
        debug=True,
        threaded=True
    )