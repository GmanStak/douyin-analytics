"""
项目全局配置文件
"""
import os
from pathlib import Path

# 项目根目录
BASE_DIR = Path(__file__).parent.parent

# 数据目录配置
DATA_DIR = BASE_DIR / "data"
RAW_DATA_DIR = DATA_DIR / "raw"
PROCESSED_DATA_DIR = DATA_DIR / "processed"
DB_DIR = DATA_DIR / "db"

# 确保目录存在
for dir_path in [RAW_DATA_DIR, PROCESSED_DATA_DIR, DB_DIR]:
    dir_path.mkdir(parents=True, exist_ok=True)

# 数据库配置
DB_CONFIG = {
    "path": DB_DIR / "douyin.db",
    "backup_path": DB_DIR / "backup"
}

# API配置
API_CONFIG = {
    "douyin_hot": "https://v2.xxapi.cn/api/douyinhot",
    "timeout": 10,
    "retry": 3,
    "user_agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
}

# 日志配置
LOG_CONFIG = {
    "level": "INFO",
    "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    "file": BASE_DIR / "logs" / "app.log",
    "max_bytes": 10485760,  # 10MB
    "backup_count": 5
}

# 可视化配置
CHART_CONFIG = {
    "output_dir": BASE_DIR / "dashboard" / "static" / "images",
    "dpi": 150,
    "figsize": (12, 6),
    "font": "SimHei"
}

# 定时任务配置
SCHEDULE_CONFIG = {
    "fetch_interval": 60,  # 分钟
    "report_time": "20:00"  # 每日生成报告时间
}