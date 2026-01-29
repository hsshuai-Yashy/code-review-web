"""
Git操作模块
"""
import os
import subprocess
import logging
import shutil
from config import Config

logger = logging.getLogger(__name__)


class GitHandler:
    """Git操作处理器"""
    
    def __init__(self):
        """初始化Git处理器"""
        self.timeout = Config.GIT_CLONE_TIMEOUT
        logger.info("Git处理器初始化完成")
    
    def clone_repository(self, repo_url, target_dir):
        """
        克隆仓库到指定目录（使用git init + fetch方式获取完整历史）
        
        Args:
            repo_url: 仓库URL
            target_dir: 目标目录
            
        Returns:
            bool: 是否成功
            
        Raises:
            Exception: 克隆失败时抛出异常
        """
        logger.info(f"开始克隆仓库: {repo_url} -> {target_dir}")
        
        try:
            # 确保目标目录存在
            os.makedirs(target_dir, exist_ok=True)
            
            # 1. 初始化Git仓库
            logger.info(f"初始化Git仓库: {target_dir}")
            result = subprocess.run(
                ['git', 'init'],
                cwd=target_dir,
                capture_output=True,
                text=True,
                timeout=30,
                encoding='utf-8',
                errors='replace'
            )
            
            if result.returncode != 0:
                error_msg = result.stderr or result.stdout
                logger.error(f"Git初始化失败: {error_msg}")
                raise Exception(f"Git初始化失败: {error_msg}")
            
            logger.info("Git仓库初始化成功")
            
            # 2. 添加远程仓库
            logger.info(f"添加远程仓库: {repo_url}")
            result = subprocess.run(
                ['git', 'remote', 'add', 'origin', repo_url],
                cwd=target_dir,
                capture_output=True,
                text=True,
                timeout=30,
                encoding='utf-8',
                errors='replace'
            )
            
            if result.returncode != 0:
                error_msg = result.stderr or result.stdout
                logger.error(f"添加远程仓库失败: {error_msg}")
                raise Exception(f"添加远程仓库失败: {error_msg}")
            
            logger.info("远程仓库添加成功")
            
            # 3. Fetch远程仓库（获取完整历史）
            logger.info("开始fetch远程仓库（获取完整历史）...")
            result = subprocess.run(
                ['git', 'fetch', 'origin'],
                cwd=target_dir,
                capture_output=True,
                text=True,
                timeout=self.timeout,
                encoding='utf-8',
                errors='replace'
            )
            
            if result.returncode != 0:
                error_msg = result.stderr or result.stdout
                logger.error(f"Fetch远程仓库失败: {error_msg}")
                raise Exception(f"Fetch远程仓库失败: {error_msg}")
            
            logger.info(f"Fetch远程仓库成功: {repo_url}")
            return True
            
        except subprocess.TimeoutExpired:
            error_msg = f"克隆仓库超时（超过{self.timeout}秒）"
            logger.error(error_msg)
            raise Exception(error_msg)
        except Exception as e:
            logger.error(f"克隆仓库异常: {str(e)}", exc_info=True)
            raise
    
    def checkout_branch(self, repo_dir, branch):
        """
        切换到指定分支
        
        Args:
            repo_dir: 仓库目录
            branch: 分支名
            
        Returns:
            bool: 是否成功
            
        Raises:
            Exception: 切换失败时抛出异常
        """
        logger.info(f"开始切换分支: {branch} in {repo_dir}")
        
        try:
            # 构建git checkout命令
            cmd = ['git', 'checkout', branch]
            
            # 执行命令
            result = subprocess.run(
                cmd,
                cwd=repo_dir,
                capture_output=True,
                text=True,
                timeout=30,
                encoding='utf-8',
                errors='replace'
            )
            
            if result.returncode != 0:
                error_msg = result.stderr or result.stdout
                logger.error(f"切换分支失败: {error_msg}")
                raise Exception(f"切换分支失败: {error_msg}")
            
            logger.info(f"切换分支成功: {branch}")
            return True
            
        except subprocess.TimeoutExpired:
            error_msg = "切换分支超时"
            logger.error(error_msg)
            raise Exception(error_msg)
        except Exception as e:
            logger.error(f"切换分支异常: {str(e)}", exc_info=True)
            raise
    
    def cleanup_directory(self, directory):
        """
        清理目录
        
        Args:
            directory: 要清理的目录路径
            
        Returns:
            bool: 是否成功
        """
        if not os.path.exists(directory):
            logger.info(f"目录不存在，无需清理: {directory}")
            return True
        
        try:
            shutil.rmtree(directory)
            logger.info(f"清理目录成功: {directory}")
            return True
        except Exception as e:
            logger.error(f"清理目录失败 {directory}: {str(e)}", exc_info=True)
            return False
    
    def get_latest_commit_hash(self, repo_dir):
        """
        获取最新提交的哈希值
        
        Args:
            repo_dir: 仓库目录
            
        Returns:
            str: 提交哈希值（短格式）
        """
        try:
            cmd = ['git', 'rev-parse', '--short', 'HEAD']
            result = subprocess.run(
                cmd,
                cwd=repo_dir,
                capture_output=True,
                text=True,
                timeout=10,
                encoding='utf-8',
                errors='replace'
            )
            
            if result.returncode == 0:
                commit_hash = result.stdout.strip()
                logger.info(f"获取提交哈希: {commit_hash}")
                return commit_hash
            else:
                logger.warning("获取提交哈希失败")
                return "unknown"
                
        except Exception as e:
            logger.error(f"获取提交哈希异常: {str(e)}")
            return "unknown"
    
    def verify_git_installed(self):
        """
        验证Git是否已安装
        
        Returns:
            bool: Git是否可用
        """
        try:
            result = subprocess.run(
                ['git', '--version'],
                capture_output=True,
                text=True,
                timeout=5
            )
            
            if result.returncode == 0:
                version = result.stdout.strip()
                logger.info(f"Git已安装: {version}")
                return True
            else:
                logger.error("Git未正确安装")
                return False
                
        except Exception as e:
            logger.error(f"Git验证失败: {str(e)}")
            return False
