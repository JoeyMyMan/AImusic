// 主页面交互逻辑
document.addEventListener('DOMContentLoaded', function() {
    const uploadForm = document.getElementById('uploadForm');
    const audioFileInput = document.getElementById('audioFile');
    const submitButton = uploadForm.querySelector('button[type="submit"]');
    const submitText = document.getElementById('submitText');
    const loadingSpinner = document.getElementById('loadingSpinner');
    const progressContainer = document.getElementById('progressContainer');
    const progressBar = document.getElementById('progressBar');
    const progressText = document.getElementById('progressText');

    // 文件上传处理
    uploadForm.addEventListener('submit', async function(e) {
        e.preventDefault();
        
        const file = audioFileInput.files[0];
        if (!file) {
            alert('请选择音频文件');
            return;
        }

        // 文件大小检查 (50MB限制)
        if (file.size > 50 * 1024 * 1024) {
            alert('文件大小不能超过50MB');
            return;
        }

        // 显示加载状态
        submitButton.disabled = true;
        submitText.textContent = '处理中...';
        loadingSpinner.classList.remove('d-none');
        progressContainer.classList.remove('d-none');

        try {
            const formData = new FormData();
            formData.append('audioFile', file);
            formData.append('lyricsRecognition', document.getElementById('lyricsRecognition').checked);
            formData.append('scoreGeneration', document.getElementById('scoreGeneration').checked);

            // 发送上传请求
            const response = await fetch('/upload', {
                method: 'POST',
                body: formData
            });

            if (!response.ok) {
                throw new Error(`上传失败: ${response.statusText}`);
            }

            const result = await response.json();
            
            if (result.success) {
                // 重定向到结果页面
                window.location.href = `/visualize/${result.session_id}`;
            } else {
                throw new Error(result.error || '处理失败');
            }

        } catch (error) {
            console.error('上传错误:', error);
            alert('处理失败: ' + error.message);
            
            // 重置UI状态
            submitButton.disabled = false;
            submitText.textContent = '开始处理';
            loadingSpinner.classList.add('d-none');
            progressContainer.classList.add('d-none');
        }
    });

    // 实时进度更新 (WebSocket或轮询)
    function updateProgress(progress, message) {
        progressBar.style.width = progress + '%';
        progressBar.textContent = progress + '%';
        progressText.textContent = message;
    }

    // 文件拖放功能
    const fileUploadArea = document.createElement('div');
    fileUploadArea.className = 'file-upload-area mb-3';
    fileUploadArea.innerHTML = `
        <i class="fas fa-cloud-upload-alt fa-3x mb-3" style="color: #6c757d;"></i>
        <p class="mb-2">拖放音频文件到这里</p>
        <small class="text-muted">或点击选择文件</small>
    `;
    
    audioFileInput.parentNode.insertBefore(fileUploadArea, audioFileInput);
    audioFileInput.style.display = 'none';

    // 点击区域触发文件选择
    fileUploadArea.addEventListener('click', () => {
        audioFileInput.click();
    });

    // 拖放事件处理
    fileUploadArea.addEventListener('dragover', (e) => {
        e.preventDefault();
        fileUploadArea.classList.add('dragover');
    });

    fileUploadArea.addEventListener('dragleave', () => {
        fileUploadArea.classList.remove('dragover');
    });

    fileUploadArea.addEventListener('drop', (e) => {
        e.preventDefault();
        fileUploadArea.classList.remove('dragover');
        
        const files = e.dataTransfer.files;
        if (files.length > 0) {
            const file = files[0];
            
            // 检查文件类型
            const allowedTypes = ['audio/mpeg', 'audio/wav', 'audio/flac', 'audio/x-m4a'];
            if (!allowedTypes.includes(file.type)) {
                alert('请选择有效的音频文件 (MP3, WAV, FLAC, M4A)');
                return;
            }
            
            // 创建新的FileList
            const dataTransfer = new DataTransfer();
            dataTransfer.items.add(file);
            audioFileInput.files = dataTransfer.files;
            
            // 更新UI显示文件名
            updateFileDisplay(file.name);
        }
    });

    // 文件选择变化事件
    audioFileInput.addEventListener('change', () => {
        if (audioFileInput.files.length > 0) {
            updateFileDisplay(audioFileInput.files[0].name);
        }
    });

    function updateFileDisplay(filename) {
        fileUploadArea.innerHTML = `
            <i class="fas fa-file-audio fa-3x mb-3" style="color: #28a745;"></i>
            <p class="mb-2 text-success">${filename}</p>
            <small class="text-muted">点击重新选择</small>
        `;
    }

    // 添加Font Awesome图标
    const fontAwesome = document.createElement('link');
    fontAwesome.rel = 'stylesheet';
    fontAwesome.href = 'https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0/css/all.min.css';
    document.head.appendChild(fontAwesome);
});

// 工具函数
function formatFileSize(bytes) {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
}

function validateAudioFile(file) {
    const maxSize = 50 * 1024 * 1024; // 50MB
    const allowedExtensions = ['.mp3', '.wav', '.flac', '.m4a'];
    
    if (file.size > maxSize) {
        return { valid: false, message: '文件大小不能超过50MB' };
    }
    
    const extension = '.' + file.name.split('.').pop().toLowerCase();
    if (!allowedExtensions.includes(extension)) {
        return { valid: false, message: '不支持的文件格式' };
    }
    
    return { valid: true, message: '文件验证通过' };
}