"""
日志配置模块
"""
import logging
import logging.handlers
import sys
from pathlib import Path
from config.settings import LOG_CONFIG


def setup_logging():
    """配置全局日志"""
    # 创建日志目录
    log_path = Path(LOG_CONFIG["file"])
    log_path.parent.mkdir(parents=True, exist_ok=True)

    # 根日志配置
    logging.basicConfig(
        level=getattr(logging, LOG_CONFIG["level"]),
        format=LOG_CONFIG["format"],
        handlers=[
            # 文件处理器（带轮转）
            logging.handlers.RotatingFileHandler(
                log_path,
                maxBytes=LOG_CONFIG["max_bytes"],
                backupCount=LOG_CONFIG["backup_count"],
                encoding='utf-8'
            ),
            # 控制台处理器
            logging.StreamHandler(sys.stdout)
        ]
    )

    # 获取根logger
    logger = logging.getLogger()
    logger.info("日志系统初始化完成")

    return logger


# 导出logger实例
logger = setup_logging()