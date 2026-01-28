"""
Claude执行模块
"""
import os
import subprocess
import logging
import glob
from config import Config

logger = logging.getLogger(__name__)


class ClaudeHandler:
    """Claude命令执行处理器"""
    
    def __init__(self):
        """初始化Claude处理器"""
        self.timeout = Config.CLAUDE_TIMEOUT
        self.command = Config.CLAUDE_COMMAND
        logger.info("Claude处理器初始化完成")
    
    def execute_review(self, repo_dir):
        """
        在指定目录执行Claude审查命令
        
        Args:
            repo_dir: 仓库目录
            
        Returns:
            str: 生成的审查文件名
            
        Raises:
            Exception: 执行失败时抛出异常
        """
        logger.info(f"开始执行Claude审查: {repo_dir}")
        logger.info(f"执行命令: {self.command}")
        
        try:
            # 在Windows上使用shell=True来执行命令
            # 添加 < NUL 来模拟 < /dev/null
            if os.name == 'nt':  # Windows
                full_command = f"{self.command} < NUL"
                shell = True
            else:  # Linux/Mac
                full_command = f"{self.command} < /dev/null"
                shell = True
            
            # 执行命令
            result = subprocess.run(
                full_command,
                cwd=repo_dir,
                capture_output=True,
                text=True,
                timeout=self.timeout,
                shell=shell,
                encoding='utf-8',
                errors='replace'
            )
            
            # 记录输出
            if result.stdout:
                logger.info(f"Claude输出: {result.stdout[:500]}")  # 只记录前500字符
            if result.stderr:
                logger.warning(f"Claude错误输出: {result.stderr[:500]}")
            
            # 检查返回码
            if result.returncode != 0:
                error_msg = result.stderr or result.stdout or "Claude命令执行失败"
                logger.error(f"Claude执行失败 (返回码: {result.returncode}): {error_msg}")
                raise Exception(f"Claude执行失败: {error_msg}")
            
            # 查找生成的审查文件
            review_file = self.find_review_file(repo_dir)
            
            if not review_file:
                raise Exception("未找到生成的审查报告文件")
            
            logger.info(f"Claude审查完成，生成文件: {review_file}")
            return review_file
            
        except subprocess.TimeoutExpired:
            error_msg = f"Claude执行超时（超过{self.timeout}秒）"
            logger.error(error_msg)
            raise Exception(error_msg)
        except Exception as e:
            logger.error(f"Claude执行异常: {str(e)}", exc_info=True)
            raise
    
    def find_review_file(self, repo_dir):
        """
        查找生成的review-*.md文件
        
        Args:
            repo_dir: 仓库目录
            
        Returns:
            str: 文件名（不含路径），如果未找到返回None
        """
        logger.info(f"查找审查文件: {repo_dir}")
        
        try:
            # 查找所有review-*.md文件
            pattern = os.path.join(repo_dir, 'review-*.md')
            files = glob.glob(pattern)
            
            if not files:
                logger.warning(f"未找到审查文件: {pattern}")
                return None
            
            # 如果有多个文件，选择最新的
            if len(files) > 1:
                files.sort(key=os.path.getmtime, reverse=True)
                logger.info(f"找到多个审查文件，选择最新的: {files[0]}")
            
            # 返回文件名（不含路径）
            filename = os.path.basename(files[0])
            logger.info(f"找到审查文件: {filename}")
            return filename
            
        except Exception as e:
            logger.error(f"查找审查文件异常: {str(e)}", exc_info=True)
            return None
    
    def read_review_content(self, file_path):
        """
        读取审查报告内容
        
        Args:
            file_path: 文件完整路径
            
        Returns:
            str: 文件内容
            
        Raises:
            Exception: 读取失败时抛出异常
        """
        logger.info(f"读取审查文件: {file_path}")
        
        try:
            with open(file_path, 'r', encoding='utf-8', errors='replace') as f:
                content = f.read()
            
            logger.info(f"读取审查文件成功，长度: {len(content)} 字符")
            return content
            
        except Exception as e:
            logger.error(f"读取审查文件失败: {str(e)}", exc_info=True)
            raise Exception(f"读取审查文件失败: {str(e)}")
    
    def verify_claude_installed(self):
        """
        验证Claude CLI是否已安装
        
        Returns:
            bool: Claude是否可用
        """
        try:
            result = subprocess.run(
                ['claude', '--version'],
                capture_output=True,
                text=True,
                timeout=5
            )
            
            if result.returncode == 0:
                version = result.stdout.strip()
                logger.info(f"Claude CLI已安装: {version}")
                return True
            else:
                logger.error("Claude CLI未正确安装")
                return False
                
        except FileNotFoundError:
            logger.error("Claude CLI未找到，请确保已安装")
            return False
        except Exception as e:
            logger.error(f"Claude验证失败: {str(e)}")
            return False
