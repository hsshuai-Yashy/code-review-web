"""
任务管理模块
"""
import time
import uuid
import logging
from threading import Lock

logger = logging.getLogger(__name__)


class TaskManager:
    """任务管理器（单例模式）"""
    
    _instance = None
    _lock = Lock()
    
    def __new__(cls):
        """单例模式实现"""
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
                    cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        """初始化任务管理器"""
        if self._initialized:
            return
        
        self._current_task = None
        self._initialized = True
        logger.info("任务管理器初始化完成")
    
    @classmethod
    def get_instance(cls):
        """获取单例实例"""
        return cls()
    
    def start_task(self, repo_url, branch):
        """
        启动新任务
        
        Args:
            repo_url: 仓库URL
            branch: 分支名
            
        Returns:
            dict: 任务信息
            
        Raises:
            Exception: 如果已有任务正在运行
        """
        if self.is_busy():
            raise Exception("已有任务正在运行，请等待当前任务完成")
        
        # 生成任务ID
        task_id = str(uuid.uuid4())[:8]
        
        # 创建任务信息
        self._current_task = {
            'task_id': task_id,
            'repo_url': repo_url,
            'branch': branch,
            'status': 'running',
            'start_time': time.time(),
            'end_time': None,
            'temp_dir': None,
            'result_file': None,
            'error_message': None
        }
        
        logger.info(f"启动新任务: {task_id} - {repo_url}:{branch}")
        return self._current_task.copy()
    
    def get_status(self):
        """
        获取当前任务状态
        
        Returns:
            dict: 状态信息
        """
        if self._current_task is None:
            return {
                'status': 'idle',
                'elapsed_time': 0,
                'task_id': None
            }
        
        elapsed_time = time.time() - self._current_task['start_time']
        
        return {
            'status': self._current_task['status'],
            'elapsed_time': round(elapsed_time, 2),
            'task_id': self._current_task['task_id'],
            'error_message': self._current_task.get('error_message')
        }
    
    def complete_task(self, result_file):
        """
        标记任务完成
        
        Args:
            result_file: 生成的结果文件名
        """
        if self._current_task is None:
            logger.warning("没有正在运行的任务")
            return
        
        self._current_task['status'] = 'completed'
        self._current_task['end_time'] = time.time()
        self._current_task['result_file'] = result_file
        
        elapsed = self._current_task['end_time'] - self._current_task['start_time']
        logger.info(f"任务完成: {self._current_task['task_id']} - 耗时: {elapsed:.2f}秒")
    
    def fail_task(self, error_message):
        """
        标记任务失败
        
        Args:
            error_message: 错误信息
        """
        if self._current_task is None:
            logger.warning("没有正在运行的任务")
            return
        
        self._current_task['status'] = 'failed'
        self._current_task['end_time'] = time.time()
        self._current_task['error_message'] = error_message
        
        logger.error(f"任务失败: {self._current_task['task_id']} - {error_message}")
    
    def is_busy(self):
        """
        检查是否有任务正在运行
        
        Returns:
            bool: 是否忙碌
        """
        if self._current_task is None:
            return False
        
        return self._current_task['status'] == 'running'
    
    def get_current_task(self):
        """
        获取当前任务信息
        
        Returns:
            dict: 任务信息，如果没有任务返回None
        """
        return self._current_task.copy() if self._current_task else None
    
    def set_temp_dir(self, temp_dir):
        """
        设置临时目录
        
        Args:
            temp_dir: 临时目录路径
        """
        if self._current_task:
            self._current_task['temp_dir'] = temp_dir
            logger.info(f"设置临时目录: {temp_dir}")
    
    def get_temp_dir(self):
        """
        获取临时目录
        
        Returns:
            str: 临时目录路径
        """
        if self._current_task:
            return self._current_task.get('temp_dir')
        return None
    
    def get_result_file(self):
        """
        获取结果文件名
        
        Returns:
            str: 结果文件名
        """
        if self._current_task:
            return self._current_task.get('result_file')
        return None
    
    def reset_task(self):
        """重置任务（用于测试或清理）"""
        self._current_task = None
        logger.info("任务已重置")
