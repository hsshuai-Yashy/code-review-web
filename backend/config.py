"""
配置文件
"""
import os

class Config:
    """应用配置类"""
    
    # 服务器配置
    HOST = os.getenv('HOST', '0.0.0.0')
    PORT = int(os.getenv('PORT', 5000))
    DEBUG = os.getenv('DEBUG', 'True').lower() == 'true'
    
    # 临时目录配置
    TEMP_BASE_DIR = os.path.join(os.getcwd(), 'temp_repos')
    
    # Claude命令配置
    CLAUDE_COMMAND = 'claude --agent commit-review --permission-mode acceptEdits -p "请审查最新的提交"'
    
    # 日志配置
    LOG_DIR = os.path.join(os.getcwd(), 'logs')
    LOG_FILE = os.path.join(LOG_DIR, 'code_review.log')
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
    
    # 超时配置（秒）
    GIT_CLONE_TIMEOUT = int(os.getenv('GIT_CLONE_TIMEOUT', 300))
    CLAUDE_TIMEOUT = int(os.getenv('CLAUDE_TIMEOUT', 600))
    
    # Git配置
    GIT_DEPTH = 1  # 浅克隆深度
    
    @classmethod
    def validate(cls):
        """验证配置"""
        required_dirs = [cls.TEMP_BASE_DIR, cls.LOG_DIR]
        for directory in required_dirs:
            os.makedirs(directory, exist_ok=True)
