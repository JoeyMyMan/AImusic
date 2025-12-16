// 结果页面交互逻辑
document.addEventListener('DOMContentLoaded', function() {
    // 音频播放器控制
    const audioPlayers = document.querySelectorAll('audio');
    
    audioPlayers.forEach(player => {
        player.addEventListener('play', function() {
            // 暂停其他播放器
            audioPlayers.forEach(otherPlayer => {
                if (otherPlayer !== player && !otherPlayer.paused) {
                    otherPlayer.pause();
                }
            });
        });
    });

    // 歌词文本自动滚动
    const lyricsText = document.getElementById('lyricsText');
    if (lyricsText) {
        // 如果歌词内容很长，添加滚动提示
        if (lyricsText.scrollHeight > lyricsText.clientHeight) {
            lyricsText.style.borderRight = '2px solid #007bff';
            lyricsText.title = '内容较长，可滚动查看';
        }
    }

    // 下载按钮点击统计（可选功能）
    const downloadButtons = document.querySelectorAll('a[href*="/download/"]');
    downloadButtons.forEach(button => {
        button.addEventListener('click', function(e) {
            const filename = this.href.split('/').pop();
            console.log(`下载文件: ${filename}`);
            // 这里可以添加下载统计逻辑
        });
    });

    // 添加复制歌词功能
    if (lyricsText) {
        const copyButton = document.createElement('button');
        copyButton.className = 'btn btn-sm btn-outline-secondary ms-2';
        copyButton.innerHTML = '<i class="fas fa-copy"></i> 复制歌词';
        copyButton.addEventListener('click', copyLyricsToClipboard);
        
        // 将复制按钮添加到歌词区域
        lyricsText.parentNode.style.position = 'relative';
        lyricsText.parentNode.appendChild(copyButton);
        copyButton.style.position = 'absolute';
        copyButton.style.top = '10px';
        copyButton.style.right = '10px';
    }

    // 响应式调整
    window.addEventListener('resize', adjustLayout);
    adjustLayout();

    // 添加分享功能（可选）
    addShareFunctionality();
});

// 复制歌词到剪贴板
function copyLyricsToClipboard() {
    const lyricsText = document.getElementById('lyricsText');
    if (lyricsText) {
        const textToCopy = lyricsText.textContent || lyricsText.innerText;
        
        navigator.clipboard.writeText(textToCopy).then(function() {
            // 显示复制成功提示
            showToast('歌词已复制到剪贴板', 'success');
        }).catch(function(err) {
            console.error('复制失败:', err);
            showToast('复制失败，请手动选择复制', 'error');
        });
    }
}

// 显示Toast提示
function showToast(message, type = 'info') {
    // 创建Toast元素
    const toast = document.createElement('div');
    toast.className = `toast align-items-center text-white bg-${type === 'success' ? 'success' : type === 'error' ? 'danger' : 'info'} border-0`;
    toast.style.position = 'fixed';
    toast.style.top = '20px';
    toast.style.right = '20px';
    toast.style.zIndex = '9999';
    toast.style.minWidth = '250px';
    
    toast.innerHTML = `
        <div class="d-flex">
            <div class="toast-body">
                ${message}
            </div>
            <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast"></button>
        </div>
    `;
    
    document.body.appendChild(toast);
    
    // 使用Bootstrap Toast（如果可用）
    if (typeof bootstrap !== 'undefined') {
        const bsToast = new bootstrap.Toast(toast, { delay: 3000 });
        bsToast.show();
        
        toast.addEventListener('hidden.bs.toast', function() {
            document.body.removeChild(toast);
        });
    } else {
        // 简单的自动隐藏
        setTimeout(() => {
            if (toast.parentNode) {
                document.body.removeChild(toast);
            }
        }, 3000);
    }
}

// 调整布局以适应屏幕大小
function adjustLayout() {
    const cards = document.querySelectorAll('.card');
    const windowWidth = window.innerWidth;
    
    if (windowWidth < 768) {
        // 移动端布局调整
        cards.forEach(card => {
            card.style.marginBottom = '15px';
        });
        
        // 调整音频播放器大小
        const audioPlayers = document.querySelectorAll('audio');
        audioPlayers.forEach(player => {
            player.style.height = '40px';
        });
    } else {
        // 桌面端布局
        cards.forEach(card => {
            card.style.marginBottom = '20px';
        });
        
        const audioPlayers = document.querySelectorAll('audio');
        audioPlayers.forEach(player => {
            player.style.height = 'auto';
        });
    }
}

// 添加分享功能
function addShareFunctionality() {
    // 检查是否支持Web Share API
    if (navigator.share) {
        const shareButton = document.createElement('button');
        shareButton.className = 'btn btn-outline-info btn-sm';
        shareButton.innerHTML = '<i class="fas fa-share-alt"></i> 分享结果';
        shareButton.style.marginLeft = '10px';
        
        shareButton.addEventListener('click', async () => {
            try {
                await navigator.share({
                    title: '音乐AI处理结果',
                    text: '看看我的音乐处理结果！',
                    url: window.location.href
                });
            } catch (err) {
                console.log('分享取消或失败:', err);
            }
        });
        
        // 添加到页面头部
        const header = document.querySelector('.d-flex.justify-content-between');
        if (header) {
            header.appendChild(shareButton);
        }
    }
}

// 键盘快捷键支持
document.addEventListener('keydown', function(e) {
    // Ctrl+C 复制歌词（当焦点不在输入框时）
    if (e.ctrlKey && e.key === 'c' && !e.target.matches('input, textarea')) {
        e.preventDefault();
        copyLyricsToClipboard();
    }
    
    // ESC 键返回首页
    if (e.key === 'Escape') {
        const backButton = document.querySelector('a[href="/"]');
        if (backButton) {
            backButton.click();
        }
    }
});

// 性能监控（开发阶段）
if (window.performance) {
    window.addEventListener('load', function() {
        const loadTime = performance.timing.loadEventEnd - performance.timing.navigationStart;
        console.log(`页面加载时间: ${loadTime}ms`);
        
        if (loadTime > 3000) {
            console.warn('页面加载较慢，建议优化');
        }
    });
}