"""
临时文件管理模块
"""
import os
import shutil
import logging
from pathlib import Path
from config import Config

logger = logging.getLogger(__name__)


class TempManager:
    """临时目录管理器"""
    
    def __init__(self, base_dir=None):
        """
        初始化临时目录管理器
        
        Args:
            base_dir: 临时目录基础路径，默认使用配置中的路径
        """
        self.base_dir = base_dir or Config.TEMP_BASE_DIR
        self._ensure_base_dir()
        logger.info(f"临时目录管理器初始化完成: {self.base_dir}")
    
    def _ensure_base_dir(self):
        """确保基础目录存在"""
        os.makedirs(self.base_dir, exist_ok=True)
    
    def create_temp_dir(self, task_id):
        """
        为任务创建临时目录
        
        Args:
            task_id: 任务唯一ID
            
        Returns:
            str: 创建的临时目录路径
        """
        temp_dir = os.path.join(self.base_dir, f"task_{task_id}")
        
        try:
            os.makedirs(temp_dir, exist_ok=True)
            logger.info(f"创建临时目录: {temp_dir}")
            return temp_dir
        except Exception as e:
            logger.error(f"创建临时目录失败: {str(e)}", exc_info=True)
            raise
    
    def cleanup_old_dirs(self):
        """清理所有旧的临时目录"""
        if not os.path.exists(self.base_dir):
            logger.info("临时目录不存在，无需清理")
            return
        
        try:
            # 获取所有子目录
            subdirs = [d for d in os.listdir(self.base_dir) 
                      if os.path.isdir(os.path.join(self.base_dir, d))]
            
            cleaned_count = 0
            for subdir in subdirs:
                dir_path = os.path.join(self.base_dir, subdir)
                try:
                    shutil.rmtree(dir_path)
                    cleaned_count += 1
                    logger.info(f"清理临时目录: {dir_path}")
                except Exception as e:
                    logger.warning(f"清理目录失败 {dir_path}: {str(e)}")
            
            logger.info(f"清理完成，共清理 {cleaned_count} 个临时目录")
            
        except Exception as e:
            logger.error(f"清理旧目录失败: {str(e)}", exc_info=True)
    
    def cleanup_task_dir(self, task_id):
        """
        清理指定任务的临时目录
        
        Args:
            task_id: 任务ID
        """
        temp_dir = os.path.join(self.base_dir, f"task_{task_id}")
        
        if not os.path.exists(temp_dir):
            logger.info(f"临时目录不存在，无需清理: {temp_dir}")
            return
        
        try:
            shutil.rmtree(temp_dir)
            logger.info(f"清理任务临时目录: {temp_dir}")
        except Exception as e:
            logger.error(f"清理任务目录失败 {temp_dir}: {str(e)}", exc_info=True)
            raise
    
    def get_task_dir(self, task_id):
        """
        获取任务临时目录路径
        
        Args:
            task_id: 任务ID
            
        Returns:
            str: 任务临时目录路径
        """
        return os.path.join(self.base_dir, f"task_{task_id}")
    
    def dir_exists(self, task_id):
        """
        检查任务目录是否存在
        
        Args:
            task_id: 任务ID
            
        Returns:
            bool: 目录是否存在
        """
        temp_dir = self.get_task_dir(task_id)
        return os.path.exists(temp_dir)
