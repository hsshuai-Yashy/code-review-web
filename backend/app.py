"""
波派AI代码审查网站 - Flask应用主文件
"""
from flask import Flask, request, jsonify, send_file, send_from_directory
from flask_cors import CORS
import os
import logging
import threading
from logger import setup_logger

# 初始化Flask应用
app = Flask(__name__, static_folder='../frontend', static_url_path='')
CORS(app)

# 设置日志
setup_logger()
logger = logging.getLogger(__name__)

# 导入配置
from config import Config
app.config.from_object(Config)

# 导入模块
from task_manager import TaskManager
from temp_manager import TempManager
from git_handler import GitHandler
from claude_handler import ClaudeHandler

# 初始化管理器
task_manager = TaskManager.get_instance()
temp_manager = TempManager()
git_handler = GitHandler()
claude_handler = ClaudeHandler()


def execute_review_task(repo_url, branch, task_id):
    """
    执行审查任务（在后台线程中运行）
    
    Args:
        repo_url: 仓库URL
        branch: 分支名
        task_id: 任务ID
    """
    temp_dir = None
    
    try:
        logger.info(f"[任务{task_id}] 开始执行审查任务")
        
        # 1. 清理旧的临时目录
        logger.info(f"[任务{task_id}] 清理旧临时目录")
        temp_manager.cleanup_old_dirs()
        
        # 2. 创建临时目录
        logger.info(f"[任务{task_id}] 创建临时目录")
        temp_dir = temp_manager.create_temp_dir(task_id)
        task_manager.set_temp_dir(temp_dir)
        
        # 3. 克隆仓库
        logger.info(f"[任务{task_id}] 开始克隆仓库: {repo_url}")
        repo_dir = os.path.join(temp_dir, 'repo')
        git_handler.clone_repository(repo_url, repo_dir)
        
        # 4. 切换分支
        logger.info(f"[任务{task_id}] 切换到分支: {branch}")
        git_handler.checkout_branch(repo_dir, branch)
        
        # 5. 执行Claude审查
        logger.info(f"[任务{task_id}] 开始执行Claude审查")
        result_file = claude_handler.execute_review(repo_dir)
        
        # 6. 标记任务完成
        task_manager.complete_task(result_file)
        logger.info(f"[任务{task_id}] 审查任务完成")
        
    except Exception as e:
        error_msg = str(e)
        logger.error(f"[任务{task_id}] 审查任务失败: {error_msg}", exc_info=True)
        task_manager.fail_task(error_msg)
    
    finally:
        # 清理临时代码目录（保留审查结果文件）
        if temp_dir:
            try:
                repo_dir = os.path.join(temp_dir, 'repo')
                if os.path.exists(repo_dir):
                    # 先移动审查文件到临时目录根
                    result_file = task_manager.get_result_file()
                    if result_file:
                        src = os.path.join(repo_dir, result_file)
                        dst = os.path.join(temp_dir, result_file)
                        if os.path.exists(src):
                            import shutil
                            shutil.move(src, dst)
                            logger.info(f"[任务{task_id}] 移动审查文件: {result_file}")
                    
                    # 删除repo目录
                    git_handler.cleanup_directory(repo_dir)
                    logger.info(f"[任务{task_id}] 清理代码目录完成")
            except Exception as e:
                logger.error(f"[任务{task_id}] 清理失败: {str(e)}")


@app.route('/')
def index():
    """返回主页面"""
    return send_from_directory(app.static_folder, 'index.html')


@app.route('/api/review', methods=['POST'])
def start_review():
    """开始代码审查"""
    try:
        data = request.get_json()
        repo_url = data.get('repo_url', '').strip()
        branch = data.get('branch', '').strip()
        
        # 输入验证
        if not repo_url or not branch:
            return jsonify({
                'success': False,
                'error': '仓库URL和分支名不能为空',
                'message': '请输入完整信息'
            }), 400
        
        # 验证URL格式
        if not repo_url.startswith('http://') and not repo_url.startswith('https://'):
            return jsonify({
                'success': False,
                'error': '仓库URL必须以http://或https://开头',
                'message': '请输入有效的URL'
            }), 400
        
        logger.info(f"收到审查请求 - 仓库: {repo_url}, 分支: {branch}")
        
        # 检查是否有任务正在运行
        if task_manager.is_busy():
            return jsonify({
                'success': False,
                'error': '系统正忙，请稍后再试',
                'message': '当前有其他用户正在使用审查服务，请等待几分钟后重试'
            }), 409
        
        # 启动任务
        task_info = task_manager.start_task(repo_url, branch)
        task_id = task_info['task_id']
        
        # 在后台线程中执行审查
        thread = threading.Thread(
            target=execute_review_task,
            args=(repo_url, branch, task_id),
            daemon=True
        )
        thread.start()
        
        return jsonify({
            'success': True,
            'data': {
                'task_id': task_id,
                'status': 'running'
            },
            'message': '审查任务已启动'
        })
        
    except Exception as e:
        logger.error(f"启动审查失败: {str(e)}", exc_info=True)
        return jsonify({
            'success': False,
            'error': str(e),
            'message': '启动审查失败'
        }), 500


@app.route('/api/status', methods=['GET'])
def get_status():
    """查询审查状态"""
    try:
        status_info = task_manager.get_status()
        
        return jsonify({
            'success': True,
            'data': status_info
        })
        
    except Exception as e:
        logger.error(f"查询状态失败: {str(e)}", exc_info=True)
        return jsonify({
            'success': False,
            'error': str(e),
            'message': '查询状态失败'
        }), 500


@app.route('/api/result', methods=['GET'])
def get_result():
    """获取审查结果"""
    try:
        # 获取当前任务
        task = task_manager.get_current_task()
        
        if not task:
            return jsonify({
                'success': False,
                'error': '没有可用的审查结果',
                'message': '请先启动审查任务'
            }), 404
        
        if task['status'] != 'completed':
            return jsonify({
                'success': False,
                'error': '审查尚未完成',
                'message': '请等待审查完成'
            }), 400
        
        # 读取审查文件
        result_file = task['result_file']
        temp_dir = task['temp_dir']
        file_path = os.path.join(temp_dir, result_file)
        
        if not os.path.exists(file_path):
            return jsonify({
                'success': False,
                'error': '审查文件不存在',
                'message': '审查文件可能已被清理'
            }), 404
        
        content = claude_handler.read_review_content(file_path)
        
        return jsonify({
            'success': True,
            'data': {
                'markdown_content': content,
                'filename': result_file
            }
        })
        
    except Exception as e:
        logger.error(f"获取结果失败: {str(e)}", exc_info=True)
        return jsonify({
            'success': False,
            'error': str(e),
            'message': '获取结果失败'
        }), 500


@app.route('/api/download', methods=['GET'])
def download_file():
    """下载审查报告文件"""
    try:
        # 获取当前任务
        task = task_manager.get_current_task()
        
        if not task:
            return jsonify({
                'success': False,
                'error': '没有可用的审查结果',
                'message': '请先启动审查任务'
            }), 404
        
        if task['status'] != 'completed':
            return jsonify({
                'success': False,
                'error': '审查尚未完成',
                'message': '请等待审查完成'
            }), 400
        
        # 获取文件路径
        result_file = task['result_file']
        temp_dir = task['temp_dir']
        file_path = os.path.join(temp_dir, result_file)
        
        if not os.path.exists(file_path):
            return jsonify({
                'success': False,
                'error': '审查文件不存在',
                'message': '审查文件可能已被清理'
            }), 404
        
        return send_file(
            file_path,
            as_attachment=True,
            download_name=result_file,
            mimetype='text/markdown'
        )
        
    except Exception as e:
        logger.error(f"下载文件失败: {str(e)}", exc_info=True)
        return jsonify({
            'success': False,
            'error': str(e),
            'message': '下载文件失败'
        }), 500


@app.errorhandler(404)
def not_found(error):
    """404错误处理"""
    return jsonify({
        'success': False,
        'error': '资源不存在',
        'message': 'API端点不存在'
    }), 404


@app.errorhandler(500)
def internal_error(error):
    """500错误处理"""
    logger.error(f"服务器内部错误: {str(error)}", exc_info=True)
    return jsonify({
        'success': False,
        'error': '服务器内部错误',
        'message': '请查看日志获取详细信息'
    }), 500


if __name__ == '__main__':
    # 确保必要的目录存在
    os.makedirs(app.config['TEMP_BASE_DIR'], exist_ok=True)
    os.makedirs(app.config['LOG_DIR'], exist_ok=True)
    
    logger.info(f"启动Flask服务器 - {app.config['HOST']}:{app.config['PORT']}")
    app.run(
        host=app.config['HOST'],
        port=app.config['PORT'],
        debug=app.config['DEBUG']
    )
