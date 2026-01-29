/**
 * 波派AI代码审查网站 - 前端逻辑
 */

// 应用状态管理
class AppState {
    constructor() {
        this.status = 'idle'; // idle, running, completed, failed
        this.startTime = null;
        this.timerInterval = null;
        this.taskId = null;
        this.pollInterval = null;
    }

    startReview() {
        this.status = 'running';
        this.startTime = Date.now();
        this.startTimer();
        this.startPolling();
    }

    completeReview() {
        this.status = 'completed';
        this.stopTimer();
        this.stopPolling();
    }

    failReview() {
        this.status = 'failed';
        this.stopTimer();
        this.stopPolling();
    }

    reset() {
        this.status = 'idle';
        this.startTime = null;
        this.taskId = null;
        this.stopTimer();
        this.stopPolling();
    }

    startTimer() {
        this.updateTimer();
        this.timerInterval = setInterval(() => {
            this.updateTimer();
        }, 1000);
    }

    stopTimer() {
        if (this.timerInterval) {
            clearInterval(this.timerInterval);
            this.timerInterval = null;
        }
    }

    updateTimer() {
        const elapsed = Math.floor((Date.now() - this.startTime) / 1000);
        const minutes = Math.floor(elapsed / 60);
        const seconds = elapsed % 60;
        const timerElement = document.getElementById('timer');
        if (timerElement) {
            timerElement.textContent = 
                `${minutes.toString().padStart(2, '0')}:${seconds.toString().padStart(2, '0')}`;
        }
    }

    startPolling() {
        this.pollInterval = setInterval(async () => {
            await apiClient.checkStatus();
        }, 2000); // 每2秒轮询一次
    }

    stopPolling() {
        if (this.pollInterval) {
            clearInterval(this.pollInterval);
            this.pollInterval = null;
        }
    }
}

// API客户端
class APIClient {
    constructor() {
        this.baseURL = '';
    }

    async startReview(repoUrl, branch) {
        try {
            const response = await fetch('/api/review', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    repo_url: repoUrl,
                    branch: branch
                })
            });

            const data = await response.json();
            
            if (!response.ok) {
                throw new Error(data.error || '启动审查失败');
            }

            return data;
        } catch (error) {
            console.error('API Error:', error);
            throw error;
        }
    }

    async checkStatus() {
        try {
            const response = await fetch('/api/status');
            const data = await response.json();

            if (!response.ok) {
                throw new Error(data.error || '查询状态失败');
            }

            // 根据状态更新UI
            if (data.data.status === 'completed') {
                appState.completeReview();
                await this.getResult();
            } else if (data.data.status === 'failed') {
                appState.failReview();
                ui.showError(data.data.error_message || '审查失败');
            }

            return data;
        } catch (error) {
            console.error('Status Check Error:', error);
            return null;
        }
    }

    async getResult() {
        try {
            const response = await fetch('/api/result');
            const data = await response.json();

            if (!response.ok) {
                throw new Error(data.error || '获取结果失败');
            }

            ui.showResult(data.data.markdown_content, data.data.filename);
            return data;
        } catch (error) {
            console.error('Get Result Error:', error);
            ui.showError('获取审查结果失败: ' + error.message);
        }
    }

    downloadFile() {
        window.location.href = '/api/download';
    }
}

// UI控制器
class UIController {
    constructor() {
        this.elements = {
            inputSection: document.getElementById('input-section'),
            statusSection: document.getElementById('status-section'),
            resultSection: document.getElementById('result-section'),
            errorSection: document.getElementById('error-section'),
            repoUrl: document.getElementById('repo-url'),
            branch: document.getElementById('branch'),
            startBtn: document.getElementById('start-btn'),
            downloadBtn: document.getElementById('download-btn'),
            retryBtn: document.getElementById('retry-btn'),
            inputError: document.getElementById('input-error'),
            errorMessage: document.getElementById('error-message'),
            markdownContent: document.getElementById('markdown-content')
        };
    }

    showInputSection() {
        this.elements.inputSection.style.display = 'block';
        this.elements.statusSection.style.display = 'none';
        this.elements.resultSection.style.display = 'none';
        this.elements.errorSection.style.display = 'none';
    }

    showStatusSection() {
        this.elements.inputSection.style.display = 'none';
        this.elements.statusSection.style.display = 'block';
        this.elements.resultSection.style.display = 'none';
        this.elements.errorSection.style.display = 'none';
    }

    showResult(markdownContent, filename) {
        this.elements.inputSection.style.display = 'none';
        this.elements.statusSection.style.display = 'none';
        this.elements.resultSection.style.display = 'block';
        this.elements.errorSection.style.display = 'none';

        // 渲染Markdown
        const html = marked.parse(markdownContent);
        this.elements.markdownContent.innerHTML = html;

        // 代码高亮
        this.elements.markdownContent.querySelectorAll('pre code').forEach((block) => {
            hljs.highlightElement(block);
        });
    }

    showError(errorMsg) {
        this.elements.inputSection.style.display = 'none';
        this.elements.statusSection.style.display = 'none';
        this.elements.resultSection.style.display = 'none';
        this.elements.errorSection.style.display = 'block';
        this.elements.errorMessage.textContent = errorMsg;
    }

    showInputError(message) {
        this.elements.inputError.innerHTML = message;
        this.elements.inputError.classList.add('show');
        
        // 5秒后自动隐藏错误提示
        setTimeout(() => {
            this.hideInputError();
        }, 5000);
    }

    hideInputError() {
        this.elements.inputError.textContent = '';
        this.elements.inputError.classList.remove('show');
    }

    disableStartButton() {
        this.elements.startBtn.disabled = true;
        this.elements.startBtn.querySelector('.btn-text').textContent = '审查中...';
    }

    enableStartButton() {
        this.elements.startBtn.disabled = false;
        this.elements.startBtn.querySelector('.btn-text').textContent = '开始审查';
    }

    validateInput() {
        const repoUrl = this.elements.repoUrl.value.trim();
        const branch = this.elements.branch.value.trim();

        if (!repoUrl) {
            this.showInputError('请输入Git仓库URL');
            return false;
        }

        if (!branch) {
            this.showInputError('请输入分支名');
            return false;
        }

        // 验证URL格式
        if (!repoUrl.startsWith('http://') && !repoUrl.startsWith('https://')) {
            this.showInputError('仓库URL必须以http://或https://开头');
            return false;
        }

        this.hideInputError();
        return true;
    }

    clearInputs() {
        this.elements.repoUrl.value = '';
        this.elements.branch.value = '';
        this.hideInputError();
    }
}

// 全局实例
const appState = new AppState();
const apiClient = new APIClient();
const ui = new UIController();

// 事件处理
async function handleStartReview() {
    // 验证输入
    if (!ui.validateInput()) {
        return;
    }

    const repoUrl = ui.elements.repoUrl.value.trim();
    const branch = ui.elements.branch.value.trim();

    try {
        // 禁用按钮
        ui.disableStartButton();

        // 启动审查
        const result = await apiClient.startReview(repoUrl, branch);
        
        if (result.success) {
            appState.taskId = result.data.task_id;
            appState.startReview();
            ui.showStatusSection();
        } else {
            throw new Error(result.error || '启动审查失败');
        }
    } catch (error) {
        ui.showInputError(error.message);
        ui.enableStartButton();
    }
}

function handleDownload() {
    apiClient.downloadFile();
}

function handleRetry() {
    appState.reset();
    ui.enableStartButton();
    ui.showInputSection();
}

// 初始化
document.addEventListener('DOMContentLoaded', () => {
    // 绑定事件
    ui.elements.startBtn.addEventListener('click', handleStartReview);
    ui.elements.downloadBtn.addEventListener('click', handleDownload);
    ui.elements.retryBtn.addEventListener('click', handleRetry);

    // 输入框回车事件
    ui.elements.repoUrl.addEventListener('keypress', (e) => {
        if (e.key === 'Enter') {
            ui.elements.branch.focus();
        }
    });

    ui.elements.branch.addEventListener('keypress', (e) => {
        if (e.key === 'Enter') {
            handleStartReview();
        }
    });

    // 配置marked选项
    if (typeof marked !== 'undefined') {
        marked.setOptions({
            breaks: true,
            gfm: true
        });
    }

    console.log('波派AI代码审查网站已加载');
});
