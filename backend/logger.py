"""
日志配置模块
"""
import logging
import os
from logging.handlers import RotatingFileHandler
from config import Config


def setup_logger():
    """配置日志系统"""
    
    # 确保日志目录存在
    os.makedirs(Config.LOG_DIR, exist_ok=True)
    
    # 获取日志级别
    log_level = getattr(logging, Config.LOG_LEVEL.upper(), logging.INFO)
    
    # 配置根日志记录器
    root_logger = logging.getLogger()
    root_logger.setLevel(log_level)
    
    # 清除现有的处理器
    root_logger.handlers.clear()
    
    # 日志格式
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    # 文件处理器（带日志轮转）
    file_handler = RotatingFileHandler(
        Config.LOG_FILE,
        maxBytes=10 * 1024 * 1024,  # 10MB
        backupCount=5,
        encoding='utf-8'
    )
    file_handler.setLevel(log_level)
    file_handler.setFormatter(formatter)
    root_logger.addHandler(file_handler)
    
    # 控制台处理器
    console_handler = logging.StreamHandler()
    console_handler.setLevel(log_level)
    console_handler.setFormatter(formatter)
    root_logger.addHandler(console_handler)
    
    # 记录启动信息
    logging.info("日志系统初始化完成")
    logging.info(f"日志文件: {Config.LOG_FILE}")
    logging.info(f"日志级别: {Config.LOG_LEVEL}")


def get_logger(name):
    """获取指定名称的日志记录器"""
    return logging.getLogger(name)
